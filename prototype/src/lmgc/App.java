package lmgc;

import java.awt.AWTException;
import java.awt.BorderLayout;
import java.awt.Color;
import java.awt.Desktop;
import java.awt.Dimension;
import java.awt.FlowLayout;
import java.awt.Font;
import java.awt.GraphicsEnvironment;
import java.awt.GridBagConstraints;
import java.awt.GridBagLayout;
import java.awt.Insets;
import java.awt.Rectangle;
import java.awt.Robot;
import java.awt.Toolkit;
import java.awt.datatransfer.StringSelection;
import java.awt.event.KeyEvent;
import java.awt.event.WindowAdapter;
import java.awt.event.WindowEvent;
import java.awt.image.BufferedImage;
import java.io.BufferedReader;
import java.io.File;
import java.io.IOException;
import java.io.InputStreamReader;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.LocalTime;
import java.time.format.DateTimeFormatter;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import javax.imageio.ImageIO;
import javax.swing.AbstractAction;
import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JCheckBox;
import javax.swing.JComboBox;
import javax.swing.JComponent;
import javax.swing.JFileChooser;
import javax.swing.JFrame;
import javax.swing.JProgressBar;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.JSpinner;
import javax.swing.JTabbedPane;
import javax.swing.JTable;
import javax.swing.JTextArea;
import javax.swing.JTextField;
import javax.swing.KeyStroke;
import javax.swing.SpinnerNumberModel;
import javax.swing.SwingUtilities;
import javax.swing.Timer;
import javax.swing.UIManager;
import javax.swing.filechooser.FileNameExtensionFilter;
import javax.swing.table.AbstractTableModel;

/** Desktop prototype: device setup, arm/E-stop, event mapping, screen watcher, local event API. */
public final class App {
    private static final DateTimeFormatter TS = DateTimeFormatter.ofPattern("HH:mm:ss");

    private final Config cfg = new Config(Config.defaultDir());
    private final EventMapping mapping = EventMapping.defaults();
    private final ExecutorService dispatcher = Executors.newSingleThreadExecutor(daemon("dispatch"));
    private final ExecutorService stopper = Executors.newSingleThreadExecutor(daemon("estop"));
    private final ScheduledExecutorService sched = Executors.newSingleThreadScheduledExecutor(daemon("health"));
    private Governor gov;
    private ScreenWatcher watcher;
    private LocalEventServer api;
    private Robot robot;
    private volatile boolean deviceChecked;
    private volatile Process vodProcess;
    private volatile Process audioProcess;

    private JFrame frame;
    private final JTextArea logArea = new JTextArea();
    private final JLabel deviceLbl = new JLabel();
    private final JLabel armLbl = new JLabel();
    private final JLabel telemetryLbl = new JLabel("Accepted: 0 | Cooldown: 0 | Duplicate: 0 | LowConf: 0 | Blocked: 0 | Queue: 0 | API: OFF");
    private final JProgressBar pulseBar = new JProgressBar(0, 5);
    private final JButton armBtn = new JButton("ARM");
    private final JButton recoverBtn = new JButton("Recover Session");
    private JButton vodToggleBtn;
    private JButton audioToggleBtn;
    private RulesModel rulesModel;

    public static void main(String[] args) {
        // Make Robot coordinates == physical pixels so screenshot files line up on HiDPI displays.
        System.setProperty("sun.java2d.uiScale", "1");
        SwingUtilities.invokeLater(() -> new App().start());
    }

    private static java.util.concurrent.ThreadFactory daemon(String name) {
        return r -> {
            Thread t = new Thread(r, name);
            t.setDaemon(true);
            return t;
        };
    }

    private void start() {
        cfg.load();
        UiTheme.apply(cfg.getBool("ui.darkMode"));
        mapping.loadFrom(cfg.props);
        saveConfig(); // persist generated API token on first launch so external scripts keep working
        gov = new Governor(buildTransport(), mapping, dispatcher, stopper, System::currentTimeMillis, this::log);
        gov.setOnChange(() -> SwingUtilities.invokeLater(this::refreshStatus));
        try {
            robot = new Robot();
        } catch (AWTException | SecurityException e) {
            log("Screen capture unavailable: " + e.getMessage());
        }
        watcher = new ScreenWatcher(this::capture, gov::submit, System::currentTimeMillis);
        watcher.setFps(cfg.getInt("watcher.fps", 8));
        watcher.rules().addAll(cfg.loadRules());
        api = new LocalEventServer(new LocalEventServer.Handler() {
            @Override
            public Governor.Decision onEvent(GameEvent e) {
                Governor.Decision d = gov.submit(e);
                if (d == Governor.Decision.ACCEPTED) {
                    EventMapping.Pattern p = mapping.get(e.type());
                    int lv = p == null ? 3 : Governor.clampLevel(p.level);
                    SwingUtilities.invokeLater(() -> {
                        pulseBar.setValue(lv);
                        pulseBar.setString("Pulse L" + lv);
                    });
                }
                return d;
            }

            @Override
            public void onEstop(String why) {
                stopAllSubprocesses();
                gov.emergencyStop(why);
            }

            @Override
            public String status() {
                return "{\"armed\":" + gov.isArmed() + ",\"healthy\":" + gov.isHealthy() + ",\"pending\":" + gov.pending() + "}";
            }

            @Override
            public String statsJson() {
                var st = gov.stats();
                StringBuilder sb = new StringBuilder("{");
                sb.append("\"armed\":").append(gov.isArmed());
                sb.append(",\"healthy\":").append(gov.isHealthy());
                sb.append(",\"uncertain\":").append(gov.isUncertain());
                sb.append(",\"pending\":").append(gov.pending());
                for (Governor.Decision dec : Governor.Decision.values()) {
                    sb.append(",\"").append(dec.name()).append("\":").append(st.getOrDefault(dec, 0));
                }
                sb.append("}");
                return sb.toString();
            }
        }, cfg.get("api.token"), this::log);

        buildUi();
        if (cfg.getBool("api.autostart")) startApi();
        sched.scheduleWithFixedDelay(() -> {
            if (deviceChecked) gov.checkHealth();
        }, 10, 10, TimeUnit.SECONDS);
        sched.scheduleWithFixedDelay(gov::enforceFreshness, 2, 2, TimeUnit.SECONDS);
        log("Started DISARMED. No device command is sent until you Check Device and press ARM.");
        log("Config folder: " + cfg.dir);
    }

    private DeviceTransport buildTransport() {
        if (cfg.getBool("dryRun")) return new DryRunTransport(this::log);
        return new LovenseLanTransport(cfg.get("lovense.host"), cfg.getInt("lovense.port", 30010), cfg.getBool("lovense.https"));
    }

    private BufferedImage capture(Rectangle r) {
        if (robot == null) throw new IllegalStateException("no robot");
        return robot.createScreenCapture(r);
    }

    // ------------------------------------------------------------------ UI

    private void buildUi() {
        boolean dark = cfg.getBool("ui.darkMode");
        frame = new JFrame("Lovense Multi-Game Companion — v0.2");
        frame.setDefaultCloseOperation(JFrame.DO_NOTHING_ON_CLOSE);
        frame.addWindowListener(new WindowAdapter() {
            @Override
            public void windowClosing(WindowEvent e) {
                shutdown();
            }
        });

        JButton estop = new JButton("EMERGENCY STOP  (Esc / F12)");
        UiTheme.styleDangerButton(estop);
        estop.setFont(estop.getFont().deriveFont(Font.BOLD, 18f));
        estop.setPreferredSize(new Dimension(340, 52));
        estop.addActionListener(e -> {
            stopAllSubprocesses();
            gov.emergencyStop("button");
        });

        UiTheme.stylePrimaryButton(armBtn, dark);
        armBtn.setFont(armBtn.getFont().deriveFont(Font.BOLD, 16f));
        armBtn.setPreferredSize(new Dimension(130, 52));
        armBtn.addActionListener(e -> {
            if (gov.isArmed()) gov.disarm("user");
            else gov.arm();
        });

        JPanel status = new JPanel(new GridBagLayout());
        GridBagConstraints c = new GridBagConstraints();
        c.insets = new Insets(2, 6, 2, 6);
        c.anchor = GridBagConstraints.WEST;
        c.gridx = 0;
        c.gridy = 0;
        status.add(armLbl, c);
        c.gridy = 1;
        status.add(deviceLbl, c);
        armLbl.setFont(armLbl.getFont().deriveFont(Font.BOLD, 16f));

        JPanel top = new JPanel(new BorderLayout());
        top.setBorder(BorderFactory.createEmptyBorder(8, 8, 4, 8));
        top.add(status, BorderLayout.CENTER);
        JPanel topBtns = new JPanel(new FlowLayout(FlowLayout.RIGHT));
        recoverBtn.setVisible(false);
        recoverBtn.addActionListener(e -> confirmRecoverSession());
        topBtns.add(recoverBtn);
        topBtns.add(armBtn);
        topBtns.add(estop);
        top.add(topBtns, BorderLayout.EAST);

        pulseBar.setStringPainted(true);
        pulseBar.setString("Idle");
        pulseBar.setPreferredSize(new Dimension(150, 20));
        JPanel telemetryStrip = new JPanel(new BorderLayout(8, 0));
        telemetryStrip.setBorder(UiTheme.cardBorder(null));
        UiTheme.styleSurface(telemetryStrip, dark);
        telemetryLbl.setFont(new Font(Font.MONOSPACED, Font.PLAIN, 12));
        telemetryStrip.add(telemetryLbl, BorderLayout.CENTER);
        telemetryStrip.add(pulseBar, BorderLayout.EAST);

        JPanel headerWrap = new JPanel(new BorderLayout(0, 4));
        headerWrap.setBorder(BorderFactory.createEmptyBorder(0, 8, 4, 8));
        headerWrap.add(top, BorderLayout.NORTH);
        headerWrap.add(telemetryStrip, BorderLayout.SOUTH);

        JTabbedPane tabs = new JTabbedPane();
        tabs.addTab("Device", deviceTab());
        tabs.addTab("Events", eventsTab());
        tabs.addTab("Screen Watch", screenTab());
        tabs.addTab("YouTube / VOD & DL", youtubeTab());
        tabs.addTab("Integrations", integrationsTab());

        logArea.setEditable(false);
        logArea.setFont(new Font(Font.MONOSPACED, Font.PLAIN, 12));
        UiTheme.styleTextArea(logArea, dark);
        JScrollPane logScroll = new JScrollPane(logArea);
        logScroll.setPreferredSize(new Dimension(960, 185));

        JButton clearLogBtn = new JButton("Clear Log");
        clearLogBtn.addActionListener(e -> logArea.setText(""));
        JButton exportLogBtn = new JButton("Export Log...");
        exportLogBtn.addActionListener(e -> exportLogToFile());
        JPanel logHeader = new JPanel(new BorderLayout());
        logHeader.add(new JLabel("  Activity & Safety Log"), BorderLayout.WEST);
        JPanel logBtns = new JPanel(new FlowLayout(FlowLayout.RIGHT, 6, 2));
        logBtns.add(clearLogBtn);
        logBtns.add(exportLogBtn);
        logHeader.add(logBtns, BorderLayout.EAST);
        JPanel logPanel = new JPanel(new BorderLayout());
        logPanel.setBorder(UiTheme.cardBorder(null));
        logPanel.add(logHeader, BorderLayout.NORTH);
        logPanel.add(logScroll, BorderLayout.CENTER);

        frame.getContentPane().add(headerWrap, BorderLayout.NORTH);
        frame.getContentPane().add(tabs, BorderLayout.CENTER);
        frame.getContentPane().add(logPanel, BorderLayout.SOUTH);

        JComponent root = frame.getRootPane();
        AbstractAction stopAction = new AbstractAction() {
            @Override
            public void actionPerformed(java.awt.event.ActionEvent e) {
                stopAllSubprocesses();
                gov.emergencyStop("hotkey");
            }
        };
        root.getInputMap(JComponent.WHEN_IN_FOCUSED_WINDOW).put(KeyStroke.getKeyStroke(KeyEvent.VK_ESCAPE, 0), "estop");
        root.getInputMap(JComponent.WHEN_IN_FOCUSED_WINDOW).put(KeyStroke.getKeyStroke(KeyEvent.VK_F12, 0), "estop");
        root.getActionMap().put("estop", stopAction);

        frame.setSize(1080, 820);
        frame.setLocationRelativeTo(null);
        refreshStatus();
        frame.setVisible(true);
    }

    private JPanel form() {
        JPanel p = new JPanel(new GridBagLayout());
        p.setBorder(BorderFactory.createEmptyBorder(10, 10, 10, 10));
        return p;
    }

    private void row(JPanel p, int y, String label, JComponent comp) {
        GridBagConstraints c = new GridBagConstraints();
        c.insets = new Insets(4, 4, 4, 4);
        c.gridy = y;
        c.gridx = 0;
        c.anchor = GridBagConstraints.EAST;
        p.add(new JLabel(label), c);
        c.gridx = 1;
        c.anchor = GridBagConstraints.WEST;
        c.fill = GridBagConstraints.HORIZONTAL;
        c.weightx = 1;
        p.add(comp, c);
    }

    private JComponent deviceTab() {
        JPanel p = form();
        JCheckBox dry = new JCheckBox("Dry run (simulated toy, no network)", cfg.getBool("dryRun"));
        JTextField host = new JTextField(cfg.get("lovense.host"), 28);
        JTextField port = new JTextField(cfg.get("lovense.port"), 6);
        JCheckBox https = new JCheckBox("HTTPS (recommended; port 30010)", cfg.getBool("lovense.https"));
        JLabel health = new JLabel("Not checked");
        JButton check = new JButton("Apply settings + Check Device (read-only GetToys)");
        check.addActionListener(e -> {
            try {
                cfg.set("dryRun", dry.isSelected());
                cfg.set("lovense.host", host.getText().trim());
                cfg.set("lovense.port", Integer.parseInt(port.getText().trim()));
                cfg.set("lovense.https", https.isSelected());
                gov.setTransport(buildTransport());
                saveConfig();
            } catch (RuntimeException ex) {
                JOptionPane.showMessageDialog(frame, "Invalid setting: " + ex.getMessage());
                return;
            }
            health.setText("Checking...");
            check.setEnabled(false);
            new Thread(() -> {
                DeviceTransport.Health h = gov.checkHealth();
                deviceChecked = true;
                SwingUtilities.invokeLater(() -> {
                    health.setText((h.ok() ? "OK: " : "NOT READY: ") + h.detail());
                    check.setEnabled(true);
                });
                log("Device check: " + h.detail());
            }, "check").start();
        });
        JCheckBox darkModeBox = new JCheckBox("Dark Slate Theme (takes full effect on restart)", cfg.getBool("ui.darkMode"));
        darkModeBox.addActionListener(e -> {
            cfg.set("ui.darkMode", darkModeBox.isSelected());
            saveConfig();
            log("Saved ui.darkMode=" + darkModeBox.isSelected());
        });

        JButton presetDry = new JButton("Dry Run (Safe Sim)");
        presetDry.addActionListener(e -> {
            dry.setSelected(true);
            host.setText("127-0-0-1.lovense.club");
            port.setText("30010");
            https.setSelected(true);
        });
        JButton presetPc = new JButton("PC Lovense Remote (HTTPS :30010)");
        presetPc.addActionListener(e -> {
            dry.setSelected(false);
            host.setText("127-0-0-1.lovense.club");
            port.setText("30010");
            https.setSelected(true);
        });
        JButton presetPhone = new JButton("Phone LAN Remote (HTTPS :30010)");
        presetPhone.addActionListener(e -> {
            dry.setSelected(false);
            if (host.getText().contains("127-0-0-1")) host.setText("192.168.1.23");
            port.setText("30010");
            https.setSelected(true);
        });
        JPanel presetRow = new JPanel(new FlowLayout(FlowLayout.LEFT, 6, 0));
        presetRow.add(presetDry);
        presetRow.add(presetPc);
        presetRow.add(presetPhone);

        row(p, 0, "Quick Presets:", presetRow);
        row(p, 1, "", dry);
        row(p, 2, "Host:", host);
        row(p, 3, "Port:", port);
        row(p, 4, "", https);
        row(p, 5, "Appearance:", darkModeBox);
        row(p, 6, "", check);
        row(p, 7, "Status:", health);
        JTextArea help = new JTextArea("""
                Setup:
                 1. Open Lovense Remote, connect your toy, enable Game Mode (Remote > Discover/Me > Game Mode).
                 2. PC Remote: host 127-0-0-1.lovense.club, port 30010, HTTPS.
                    Phone Remote: enter the IP shown in Game Mode (e.g. 192.168.1.23) and its displayed SSL Port
                    (e.g. 30010 or 30012 — never copy the HTTP Port into HTTPS); the app converts the IP to
                    192-168-1-23.lovense.club so the TLS certificate validates.
                    (Plain HTTP port 20010 also works if you untick HTTPS — local RFC1918 LAN only.)
                 3. Untick Dry run, press Apply + Check. READY needs a valid reply with >= 1 toy.
                 4. Press ARM. Use Events tab 'Test' to feel a pulse. Esc/F12 or the red button stops everything.
                Safety caps (not editable): level 1..5 of Lovense 0..20, 2..3 s per pulse, 2 s cooldown,
                3 s duplicate window, queue 32, auto-disarm if the device check fails or goes stale (30 s).
                """);
        help.setEditable(false);
        help.setOpaque(false);
        help.setFont(new Font(Font.SANS_SERIF, Font.PLAIN, 12));
        GridBagConstraints c = new GridBagConstraints();
        c.gridy = 8;
        c.gridx = 0;
        c.gridwidth = 2;
        c.fill = GridBagConstraints.BOTH;
        c.weighty = 1;
        c.insets = new Insets(12, 4, 4, 4);
        p.add(help, c);
        return p;
    }

    private JComponent eventsTab() {
        List<String> types = mapping.types();
        AbstractTableModel model = new AbstractTableModel() {
            final String[] cols = {"Event type", "Enabled", "Level (1-5)", "Seconds (2-3)", "Min confidence"};

            @Override
            public int getRowCount() {
                return types.size();
            }

            @Override
            public int getColumnCount() {
                return cols.length;
            }

            @Override
            public String getColumnName(int c) {
                return cols[c];
            }

            @Override
            public Class<?> getColumnClass(int c) {
                return switch (c) {
                    case 1 -> Boolean.class;
                    case 2, 3 -> Integer.class;
                    case 4 -> Double.class;
                    default -> String.class;
                };
            }

            @Override
            public boolean isCellEditable(int r, int c) {
                return c > 0;
            }

            @Override
            public Object getValueAt(int r, int c) {
                EventMapping.Pattern p = mapping.get(types.get(r));
                return switch (c) {
                    case 0 -> types.get(r);
                    case 1 -> p.enabled;
                    case 2 -> p.level;
                    case 3 -> p.seconds;
                    default -> p.minConfidence;
                };
            }

            @Override
            public void setValueAt(Object v, int r, int c) {
                EventMapping.Pattern p = mapping.get(types.get(r));
                switch (c) {
                    case 1 -> p.enabled = (Boolean) v;
                    case 2 -> p.level = Governor.clampLevel((Integer) v);
                    case 3 -> p.seconds = Governor.clampSeconds((Integer) v);
                    case 4 -> p.minConfidence = Math.max(0, Math.min(1, (Double) v));
                    default -> { }
                }
                fireTableRowsUpdated(r, r);
                saveConfig();
            }
        };
        JTable table = new JTable(model);
        UiTheme.styleTable(table, cfg.getBool("ui.darkMode"));

        JPanel presetBar = new JPanel(new FlowLayout(FlowLayout.LEFT, 6, 4));
        presetBar.add(new JLabel("Game Presets:"));
        for (String[] item : new String[][]{
                {"Overwatch 2", "overwatch2"},
                {"Fortnite", "fortnite"},
                {"Universal FPS", "universal_fps"},
                {"Gentle Safe (Max 3)", "gentle_safe"},
                {"Reset Defaults", "defaults"}
        }) {
            JButton btn = new JButton(item[0]);
            String key = item[1];
            btn.addActionListener(e -> {
                mapping.applyGamePreset(key);
                model.fireTableDataChanged();
                saveConfig();
                log("Applied event preset: " + key);
            });
            presetBar.add(btn);
        }

        JComboBox<String> which = new JComboBox<>(types.toArray(new String[0]));
        JButton fire = new JButton("Fire test event (goes through all safety checks)");
        fire.addActionListener(e -> gov.submit(GameEvent.manual((String) which.getSelectedItem())));
        JPanel south = new JPanel(new FlowLayout(FlowLayout.LEFT));
        south.add(new JLabel("Manual trigger:"));
        south.add(which);
        south.add(fire);
        JPanel p = new JPanel(new BorderLayout());
        p.add(presetBar, BorderLayout.NORTH);
        p.add(new JScrollPane(table), BorderLayout.CENTER);
        p.add(south, BorderLayout.SOUTH);
        return p;
    }

    private JComponent screenTab() {
        rulesModel = new RulesModel(watcher.rules());
        JTable table = new JTable(rulesModel);
        JButton fromFile = new JButton("New rule from screenshot file...");
        fromFile.addActionListener(e -> newRuleFromFile());
        JButton fromScreen = new JButton("New rule from live screen (3 s delay)...");
        fromScreen.addActionListener(e -> newRuleFromScreen());
        JButton remove = new JButton("Remove selected");
        remove.addActionListener(e -> {
            int r = table.getSelectedRow();
            if (r >= 0) {
                watcher.rules().remove(r);
                rulesModel.fireTableDataChanged();
                saveRules();
            }
        });
        JButton peaks = new JButton("Reset peaks");
        peaks.addActionListener(e -> watcher.rules().forEach(ScreenWatcher.Rule::resetPeak));
        JButton toggle = new JButton("Start watching");
        toggle.addActionListener(e -> {
            if (watcher.isRunning()) {
                watcher.stop();
                toggle.setText("Start watching");
                log("Screen watcher stopped");
            } else {
                if (robot == null) {
                    log("Screen capture unavailable on this system");
                    return;
                }
                watcher.start();
                toggle.setText("Stop watching");
                log("Screen watcher started (" + watcher.rules().size() + " rule(s))");
            }
        });
        JSpinner fps = new JSpinner(new SpinnerNumberModel(cfg.getInt("watcher.fps", 8), 1, 30, 1));
        fps.addChangeListener(e -> {
            watcher.setFps((Integer) fps.getValue());
            cfg.set("watcher.fps", fps.getValue());
            saveConfig();
        });
        new Timer(250, e -> rulesModel.fireTableRowsUpdated(0, Math.max(0, watcher.rules().size() - 1))).start();

        JPanel btns = new JPanel(new FlowLayout(FlowLayout.LEFT));
        btns.add(fromFile);
        btns.add(fromScreen);
        btns.add(remove);
        btns.add(peaks);
        btns.add(new JLabel("  FPS:"));
        btns.add(fps);
        btns.add(toggle);
        JLabel tip = new JLabel("<html>Tip: play in <b>borderless windowed</b>. Take a screenshot when the elimination icon / kill-feed entry is visible, "
                + "box just that element, then watch the <i>Live / Peak</i> scores during a match and tune the threshold "
                + "(double-click the cell). Events still require ARM.</html>");
        tip.setBorder(BorderFactory.createEmptyBorder(6, 6, 6, 6));
        JPanel p = new JPanel(new BorderLayout());
        p.add(tip, BorderLayout.NORTH);
        p.add(new JScrollPane(table), BorderLayout.CENTER);
        p.add(btns, BorderLayout.SOUTH);
        return p;
    }

    private void newRuleFromFile() {
        JFileChooser fc = new JFileChooser(new File(System.getProperty("user.home"), "Documents"));
        fc.setFileFilter(new FileNameExtensionFilter("Images", "png", "jpg", "jpeg", "bmp"));
        if (fc.showOpenDialog(frame) != JFileChooser.APPROVE_OPTION) return;
        try {
            BufferedImage img = ImageIO.read(fc.getSelectedFile());
            if (img == null) throw new IOException("unsupported image");
            createRule(img, 0, 0);
        } catch (IOException ex) {
            JOptionPane.showMessageDialog(frame, "Could not read image: " + ex.getMessage());
        }
    }

    private void newRuleFromScreen() {
        if (robot == null) return;
        frame.setState(JFrame.ICONIFIED);
        new Thread(() -> {
            try {
                Thread.sleep(3000);
            } catch (InterruptedException ignored) {
                return;
            }
            Rectangle bounds = GraphicsEnvironment.getLocalGraphicsEnvironment().getDefaultScreenDevice()
                    .getDefaultConfiguration().getBounds();
            BufferedImage img = robot.createScreenCapture(bounds);
            SwingUtilities.invokeLater(() -> {
                frame.setState(JFrame.NORMAL);
                frame.toFront();
                createRule(img, bounds.x, bounds.y);
            });
        }, "grab").start();
    }

    private void createRule(BufferedImage img, int offsetX, int offsetY) {
        Rectangle r = RegionSelectDialog.select(frame, img);
        if (r == null) return;
        JTextField name = new JTextField("rule" + (watcher.rules().size() + 1));
        JComboBox<String> type = new JComboBox<>(mapping.types().toArray(new String[0]));
        JSpinner thr = new JSpinner(new SpinnerNumberModel(0.80, 0.30, 0.99, 0.01));
        JPanel p = new JPanel(new GridBagLayout());
        row(p, 0, "Name:", name);
        row(p, 1, "Fires event:", type);
        row(p, 2, "Threshold:", thr);
        if (JOptionPane.showConfirmDialog(frame, p, "New screen rule", JOptionPane.OK_CANCEL_OPTION) != JOptionPane.OK_OPTION) return;
        BufferedImage tpl = new BufferedImage(r.width, r.height, BufferedImage.TYPE_INT_RGB);
        tpl.getGraphics().drawImage(img.getSubimage(r.x, r.y, r.width, r.height), 0, 0, null);
        Rectangle screenRegion = new Rectangle(r.x + offsetX, r.y + offsetY, r.width, r.height);
        try {
            watcher.rules().add(new ScreenWatcher.Rule(name.getText().trim().isEmpty() ? "rule" : name.getText().trim(),
                    (String) type.getSelectedItem(), screenRegion, tpl, (Double) thr.getValue()));
        } catch (IllegalArgumentException ex) {
            JOptionPane.showMessageDialog(frame, ex.getMessage());
            return;
        }
        rulesModel.fireTableDataChanged();
        saveRules();
        log("Added screen rule at " + screenRegion);
    }

    private JComponent integrationsTab() {
        return integrationsTabImpl();
    }

    // ------------------------------------------------------------------ YouTube / VOD test tab

    private static final Pattern YT_ID = Pattern.compile("^[A-Za-z0-9_-]{11}$");
    private static final Pattern YT_V_QUERY = Pattern.compile("(?:^|&)v=([A-Za-z0-9_-]{11})(?:&|$)");

    /** Package-visible for tests: validates preset/ID/YouTube URL and returns canonical watch URI. */
    static URI buildSafeYouTubeUri(String input, int startSec) {
        String raw = input == null ? "" : input.trim();
        if (raw.isEmpty()) throw new IllegalArgumentException("YouTube URL or video ID required");
        String vid = switch (raw) {
            case "leave-pov-owcs" -> "xN0W05hOtao";
            case "owwc-finals" -> "oBcta85_RMA";
            case "creator-match" -> "vwaqHBBSRsY";
            default -> extractYouTubeId(raw);
        };
        if (vid == null || !YT_ID.matcher(vid).matches()) {
            throw new IllegalArgumentException("Only valid YouTube IDs or https://youtube.com / https://youtu.be URLs are allowed");
        }
        String suffix = startSec > 0 ? "&t=" + startSec + "s" : "";
        return URI.create("https://www.youtube.com/watch?v=" + vid + suffix);
    }

    private static String extractYouTubeId(String raw) {
        if (YT_ID.matcher(raw).matches()) return raw;
        URI uri;
        try {
            uri = URI.create(raw);
        } catch (IllegalArgumentException e) {
            return null;
        }
        if (!"https".equalsIgnoreCase(uri.getScheme()) || uri.getHost() == null) return null;
        String host = uri.getHost().toLowerCase(Locale.ROOT);
        String path = uri.getPath() == null ? "" : uri.getPath();
        if ("youtu.be".equals(host)) {
            String trimmed = path.startsWith("/") ? path.substring(1) : path;
            int slash = trimmed.indexOf('/');
            return slash >= 0 ? trimmed.substring(0, slash) : trimmed;
        }
        if (!("youtube.com".equals(host) || "www.youtube.com".equals(host) || "m.youtube.com".equals(host))) {
            return null;
        }
        if ("/watch".equals(path) && uri.getRawQuery() != null) {
            Matcher m = YT_V_QUERY.matcher(uri.getRawQuery());
            return m.find() ? m.group(1) : null;
        }
        if (path.startsWith("/live/") || path.startsWith("/shorts/") || path.startsWith("/embed/")) {
            String[] parts = path.split("/");
            return parts.length >= 3 ? parts[2] : null;
        }
        return null;
    }

    private static String detectDefaultPath(String configKey, String... candidates) {
        for (String c : candidates) {
            if (c != null && !c.isBlank() && Files.isRegularFile(Path.of(c))) return c;
        }
        return configKey;
    }

    private Path resolveRelativeScript(String... candidates) {
        for (String c : candidates) {
            Path p = Path.of(c).toAbsolutePath().normalize();
            if (Files.isRegularFile(p)) return p;
        }
        return null;
    }

    private Path resolveVodScript() {
        return resolveRelativeScript(
                "integrations/ow2_youtube_vod_runner.py",
                "app/integrations/ow2_youtube_vod_runner.py",
                "prototype/integrations/ow2_youtube_vod_runner.py",
                "../integrations/ow2_youtube_vod_runner.py");
    }

    private Path resolveDlScript(String fileName) {
        return resolveRelativeScript(
                "dl/" + fileName,
                "app/dl/" + fileName,
                "prototype/dl/" + fileName,
                "../dl/" + fileName);
    }

    private volatile Process pipelineProcess;

    private static List<String> listPulledVideos(Path... dirs) {
        List<String> out = new java.util.ArrayList<>();
        for (Path dir : dirs) {
            if (dir != null && Files.isDirectory(dir)) {
                try (var stream = Files.list(dir)) {
                    stream.filter(p -> Files.isRegularFile(p) && p.getFileName().toString().toLowerCase(Locale.ROOT).endsWith(".mp4"))
                            .sorted()
                            .forEach(p -> out.add(p.toAbsolutePath().toString()));
                } catch (IOException ignored) {
                    // ignore
                }
            }
        }
        return out;
    }

    private JComponent youtubeTab() {
        JPanel p = form();
        String userHome = System.getProperty("user.home");
        String defPy = cfg.get("vod.python");
        if (defPy == null || defPy.isBlank()) {
            defPy = detectDefaultPath("python",
                    userHome + "\\Downloads\\ow2-killfeed-baseline\\.venv\\Scripts\\python.exe");
        }
        String defModel = cfg.get("vod.model");
        if (defModel == null || defModel.isBlank()) {
            defModel = detectDefaultPath("",
                    userHome + "\\Downloads\\ow2-killfeed-baseline\\assets\\model\\killfeed.onnx",
                    "integrations/models/killfeed.onnx");
        }

        record PresetItem(String label, String url, int startSec) {
            @Override
            public String toString() { return label; }
        }
        PresetItem[] presets = {
            new PresetItem("Leave 1st-Person POV — OWCS Weibo vs Falcons (xN0W05hOtao)", "https://www.youtube.com/watch?v=xN0W05hOtao", 60),
            new PresetItem("OW World Cup 2026 Finals Day 1 (oBcta85_RMA)", "https://www.youtube.com/watch?v=oBcta85_RMA", 900),
            new PresetItem("Overwatch Creator Special Match (vwaqHBBSRsY)", "https://www.youtube.com/watch?v=vwaqHBBSRsY", 1030)
        };
        JComboBox<PresetItem> presetBox = new JComboBox<>(presets);
        JTextField urlField = new JTextField(presets[0].url(), 36);
        JSpinner startSec = new JSpinner(new SpinnerNumberModel(presets[0].startSec(), 0, 86400, 10));
        presetBox.addActionListener(e -> {
            PresetItem sel = (PresetItem) presetBox.getSelectedItem();
            if (sel != null) {
                urlField.setText(sel.url());
                startSec.setValue(sel.startSec());
            }
        });

        Path videosDir = Path.of(userHome, "Downloads", "ow2-public-gameplay", "videos");
        JComboBox<String> localVideosBox = new JComboBox<>(listPulledVideos(videosDir).toArray(new String[0]));
        JComboBox<String> engineBox = new JComboBox<>(new String[] {
            "cascade (Fast 6ms + YOLOv8s + Semantics)",
            "fast (275KB 6ms + Semantics)",
            "yolov8s (44MB + Semantics)"
        });

        JTextField pyField = new JTextField(defPy, 36);
        JTextField modelField = new JTextField(defModel, 36);
        JTextField bboxField = new JTextField(cfg.get("vod.bbox") == null ? "" : cfg.get("vod.bbox"), 18);
        JLabel roiLabel = new JLabel(bboxField.getText().isBlank()
                ? "Fullscreen Auto-ROI (top-right 16:9 killfeed — press F in YouTube)"
                : "Custom Windowed Box: " + bboxField.getText());

        JButton pickRoi = new JButton("Pick Windowed Box (3s delay)...");
        pickRoi.addActionListener(e -> pickVodBox(bboxField, roiLabel));
        JButton resetRoi = new JButton("Use Fullscreen Auto-ROI");
        resetRoi.addActionListener(e -> {
            bboxField.setText("");
            roiLabel.setText("Fullscreen Auto-ROI (top-right 16:9 killfeed — press F in YouTube)");
            cfg.set("vod.bbox", "");
            saveConfig();
        });
        JPanel roiRow = new JPanel(new FlowLayout(FlowLayout.LEFT, 4, 0));
        roiRow.add(roiLabel);
        roiRow.add(pickRoi);
        roiRow.add(resetRoi);

        JButton openBtn = new JButton("1. Open YouTube Video in Browser");
        openBtn.addActionListener(e -> {
            try {
                URI uri = buildSafeYouTubeUri(urlField.getText(), (Integer) startSec.getValue());
                Desktop.getDesktop().browse(uri);
                log("Opened YouTube VOD in browser: " + uri);
            } catch (Exception ex) {
                JOptionPane.showMessageDialog(frame, "Could not open YouTube URL: " + ex.getMessage());
            }
        });

        String engineMode = ((String) engineBox.getSelectedItem()).split(" ")[0];
        Path fnVideosDir = Path.of(System.getProperty("user.home"), "Downloads", "ow2-public-gameplay", "fortnite", "videos");
        Path clipsDir = Path.of(System.getProperty("user.home"), "Downloads", "ow2-public-gameplay", "clips");
        JComboBox<String> gameProfileBox = new JComboBox<>(new String[]{"overwatch2", "fortnite", "universal_fps"});
        gameProfileBox.addActionListener(e -> {
            String g = (String) gameProfileBox.getSelectedItem();
            localVideosBox.removeAllItems();
            for (String v : listPulledVideos("fortnite".equals(g) ? fnVideosDir : videosDir, clipsDir)) {
                localVideosBox.addItem(v);
            }
        });

        vodToggleBtn = new JButton("2. Start 2-Stage DL Watcher (YouTube)");
        vodToggleBtn.addActionListener(e -> {
            if (vodProcess != null && vodProcess.isAlive()) {
                stopVodWatcher();
            } else {
                String mode = ((String) engineBox.getSelectedItem()).split(" ")[0];
                String activeGame = (String) gameProfileBox.getSelectedItem();
                startVodWatcher(urlField.getText(), (Integer) startSec.getValue(),
                        pyField.getText().trim(), modelField.getText().trim(), bboxField.getText().trim(), mode + " --game " + activeGame);
            }
        });

        JButton replayMp4Btn = new JButton("Replay Selected MP4 -> Bridge (realtime)");
        replayMp4Btn.addActionListener(e -> {
            if (vodProcess != null && vodProcess.isAlive()) {
                stopVodWatcher();
                return;
            }
            String selected = (String) localVideosBox.getSelectedItem();
            if (selected == null || selected.isBlank()) {
                JOptionPane.showMessageDialog(frame, "No pulled .mp4 found in " + videosDir + ". Click Pull Videos first.");
                return;
            }
            String mode = ((String) engineBox.getSelectedItem()).split(" ")[0];
            String activeGame = (String) gameProfileBox.getSelectedItem();
            startLocalMp4Replay(selected, pyField.getText().trim(), modelField.getText().trim(), mode + " --game " + activeGame);
        });

        JButton pullBtn = new JButton("Pull / Refresh Public Videos");
        pullBtn.addActionListener(e -> runPullVideos(pyField.getText().trim(), videosDir, localVideosBox));

        Path processedDir = Path.of(System.getProperty("user.home"), "Downloads", "ow2-public-gameplay", "processed_videos");
        JButton processBtn = new JButton("Process Videos (Render Annotated MP4s)");
        processBtn.addActionListener(e -> {
            String mode = ((String) engineBox.getSelectedItem()).split(" ")[0];
            runProcessVideos(pyField.getText().trim(), mode, videosDir, processedDir);
        });
        JButton openProcessedBtn = new JButton("Open Processed Videos Folder");
        openProcessedBtn.addActionListener(e -> openFolder(processedDir));

        JComboBox<String> chopModeBox = new JComboBox<>(new String[]{
                "highlights (Virtual Chunks + High-Novelty Clips)",
                "virtual_only (Virtual Chunks + Cue Sheets, 0 Segment Bytes)",
                "fixed (Physical 15s Chunks + Annotated MP4s)",
                "benchmark (Run Exp A/B/C Chunking Decision Sweep)",
                "train_policy (Ingest All + Distill ONNX Predictive Envelope Policy)"
        });
        JCheckBox harvestBox = new JCheckBox("Harvest DL Crops", false);
        JButton oneClickBtn = new JButton("One-Click Ingest, Chop & Process");
        oneClickBtn.addActionListener(e -> {
            if (pipelineProcess != null && pipelineProcess.isAlive()) {
                pipelineProcess.destroyForcibly();
                pipelineProcess = null;
                oneClickBtn.setText("One-Click Ingest, Chop & Process");
                log("Stopped One-Click pipeline");
                return;
            }
            String mode = ((String) engineBox.getSelectedItem()).split(" ")[0];
            String chopChoice = ((String) chopModeBox.getSelectedItem()).split(" ")[0];
            String activeGame = (String) gameProfileBox.getSelectedItem();
            runOneClickPipeline(pyField.getText().trim(), mode, chopChoice, harvestBox.isSelected(),
                    List.of(), "fortnite".equals(activeGame) ? fnVideosDir : videosDir, clipsDir, localVideosBox, oneClickBtn, activeGame);
        });
        JButton addFilesChopBtn = new JButton("Add Video Files/Folder & Chop...");
        addFilesChopBtn.addActionListener(e -> {
            JFileChooser fc = new JFileChooser();
            fc.setMultiSelectionEnabled(true);
            fc.setFileSelectionMode(JFileChooser.FILES_AND_DIRECTORIES);
            if (fc.showOpenDialog(frame) == JFileChooser.APPROVE_OPTION) {
                List<Path> chosen = new java.util.ArrayList<>();
                for (File f : fc.getSelectedFiles()) chosen.add(f.toPath());
                String mode = ((String) engineBox.getSelectedItem()).split(" ")[0];
                String chopChoice = ((String) chopModeBox.getSelectedItem()).split(" ")[0];
                String activeGame = (String) gameProfileBox.getSelectedItem();
                runOneClickPipeline(pyField.getText().trim(), mode, chopChoice, harvestBox.isSelected(),
                        chosen, "fortnite".equals(activeGame) ? fnVideosDir : videosDir, clipsDir, localVideosBox, oneClickBtn, activeGame);
            }
        });
        JButton openClipsBtn = new JButton("Open Clips Folder");
        openClipsBtn.addActionListener(e -> openFolder(clipsDir));

        JPanel actionRow = new JPanel(new FlowLayout(FlowLayout.LEFT, 6, 0));
        actionRow.add(openBtn);
        actionRow.add(vodToggleBtn);

        JPanel localRow = new JPanel(new FlowLayout(FlowLayout.LEFT, 6, 0));
        localRow.add(replayMp4Btn);
        localRow.add(pullBtn);

        Path showcaseHtml = Path.of(System.getProperty("user.home"), "Downloads", "ow2-public-gameplay", "showcase", "index.html");
        JButton showcaseBtn = new JButton("Generate & Open Demo Showcase (HTML)");
        showcaseBtn.addActionListener(e -> runDemoShowcase(pyField.getText().trim(), clipsDir, showcaseHtml));

        JPanel processedRow = new JPanel(new FlowLayout(FlowLayout.LEFT, 6, 0));
        processedRow.add(processBtn);
        processedRow.add(openProcessedBtn);
        processedRow.add(showcaseBtn);

        JButton importReplayBtn = new JButton("Import Fortnite .replay -> Cue Sheet...");
        importReplayBtn.addActionListener(e -> {
            JFileChooser fc = new JFileChooser();
            if (fc.showOpenDialog(frame) == JFileChooser.APPROVE_OPTION && fc.getSelectedFile() != null) {
                Path script = resolveDlScript("ingest_and_chop.py");
                if (script != null) {
                    String py = pyField.getText().trim();
                    launchVodSubprocess(
                            List.of(py.isBlank() ? "python" : py, script.toString(), "--replay-file", fc.getSelectedFile().getAbsolutePath()),
                            "Parsed UE .replay -> cue sheet: " + fc.getSelectedFile().getName());
                }
            }
        });

        JPanel oneClickRow = new JPanel(new FlowLayout(FlowLayout.LEFT, 6, 0));
        oneClickRow.add(oneClickBtn);
        oneClickRow.add(addFilesChopBtn);
        oneClickRow.add(openClipsBtn);
        oneClickRow.add(harvestBox);
        oneClickRow.add(importReplayBtn);

        row(p, 0, "Game Profile:", gameProfileBox);
        row(p, 1, "Public OW2 Preset:", presetBox);
        row(p, 2, "YouTube URL / ID:", urlField);
        row(p, 3, "Start at (sec):", startSec);
        row(p, 4, "DL Engine:", engineBox);
        row(p, 5, "Video ROI:", roiRow);
        row(p, 6, "Python (.venv):", pyField);
        row(p, 7, "YOLOv8s ONNX:", modelField);
        row(p, 8, "YouTube Mode:", actionRow);
        row(p, 9, "Pulled MP4s:", localVideosBox);
        row(p, 10, "Local Replay:", localRow);
        row(p, 11, "Annotated MP4s:", processedRow);
        row(p, 12, "Chop Mode:", chopModeBox);
        row(p, 13, "One-Click Pipeline:", oneClickRow);

        JTextArea note = new JTextArea("""
                Two-Stage Multi-Class Deep Learning + HUD Telemetry Hooks (Zero Overwatch 2 / Fortnite Ban Risk):
                 • Stage 1 localizes killfeed rows (Ow2FastKillfeedDetector 275KB 6.3ms / YOLOv8s); Stage 2 classifies ally_elimination -> elimination,
                   ultimate_or_crit_elim -> final_blow, enemy_kill -> death (disabled by default so enemy kills don't vibrate!), and drops false positives.
                 • HUD Hooks (pixels-only): self_elim_banner, ultimate_meter (ult_ready + ultimate cast), multikill_combo, on_fire_portrait,
                   crosshair_hitmarker, respawn_idle_suppressor, plus Fortnite (fn_health_shield, fn_combat_popup, fn_victory_royale) & hooks_custom/.
                 • One-Click Ingest, Chop & Process: deduplicates inputs (SHA-256), runs half-open [start_pts, end_pts) virtual chunks with a 50 GB cap,
                   cuts high-novelty highlight clips + haptic cue sheets into clips/, and renders annotated MP4s into processed_videos/.
                """);
        note.setEditable(false);
        note.setOpaque(false);
        note.setFont(new Font(Font.SANS_SERIF, Font.PLAIN, 12));
        GridBagConstraints c = new GridBagConstraints();
        c.gridy = 14;
        c.gridx = 0;
        c.gridwidth = 2;
        c.fill = GridBagConstraints.BOTH;
        c.weightx = 1;
        c.weighty = 1;
        c.insets = new Insets(8, 4, 4, 4);
        p.add(note, c);
        JScrollPane scroll = new JScrollPane(p);
        scroll.setBorder(null);
        return scroll;
    }

    private void pickVodBox(JTextField bboxField, JLabel roiLabel) {
        if (robot == null) {
            log("Screen capture unavailable on this host");
            return;
        }
        frame.setState(JFrame.ICONIFIED);
        new Thread(() -> {
            try {
                Thread.sleep(3000);
            } catch (InterruptedException ignored) {
                return;
            }
            Rectangle bounds = GraphicsEnvironment.getLocalGraphicsEnvironment().getDefaultScreenDevice()
                    .getDefaultConfiguration().getBounds();
            BufferedImage img = robot.createScreenCapture(bounds);
            SwingUtilities.invokeLater(() -> {
                frame.setState(JFrame.NORMAL);
                frame.toFront();
                Rectangle r = RegionSelectDialog.select(frame, img);
                if (r != null) {
                    int x1 = r.x + bounds.x;
                    int y1 = r.y + bounds.y;
                    String box = x1 + "," + y1 + "," + (x1 + r.width) + "," + (y1 + r.height);
                    bboxField.setText(box);
                    roiLabel.setText("Custom Windowed Box: " + box);
                    cfg.set("vod.bbox", box);
                    saveConfig();
                }
            });
        }, "vod-box").start();
    }

    private void startVodWatcher(String urlInput, int startSec, String pyExe, String modelPath, String bbox, String engineMode) {
        URI uri;
        try {
            uri = buildSafeYouTubeUri(urlInput, startSec);
        } catch (IllegalArgumentException ex) {
            JOptionPane.showMessageDialog(frame, ex.getMessage());
            return;
        }
        cfg.set("vod.python", pyExe);
        cfg.set("vod.model", modelPath);
        cfg.set("vod.bbox", bbox);
        saveConfig();

        Path semModel = Path.of(System.getProperty("user.home"), "Downloads", "ow2-public-gameplay", "models", "ow2_row_semantics.onnx");
        Path dlScript = resolveDlScript("ow2_dl_pipeline.py");
        List<String> cmd = new java.util.ArrayList<>();
        cmd.add(pyExe.isBlank() ? "python" : pyExe);
        if (dlScript != null && Files.isRegularFile(semModel)) {
            String[] modeParts = engineMode.split(" ");
            cmd.add(dlScript.toString());
            cmd.add("--detector");
            cmd.add(modeParts[0]);
            if (modeParts.length >= 3 && "--game".equals(modeParts[1])) {
                cmd.add("--game");
                cmd.add(modeParts[2]);
            }
            if (!modelPath.isBlank()) {
                cmd.add("--yolov8-model");
                cmd.add(modelPath);
            }
            cmd.add("--youtube");
            cmd.add(uri.toString());
            cmd.add("--countdown");
            cmd.add("3");
        } else {
            Path script = resolveVodScript();
            if (script == null) {
                JOptionPane.showMessageDialog(frame, "Could not locate VOD runner script");
                return;
            }
            cmd.add(script.toString());
            cmd.add("--youtube");
            cmd.add(uri.toString());
            cmd.add("--countdown");
            cmd.add("3");
            if (!modelPath.isBlank()) {
                cmd.add("--model");
                cmd.add(modelPath);
            }
        }
        if (!bbox.isBlank()) {
            cmd.add("--bbox");
            cmd.add(bbox);
        }
        launchVodSubprocess(cmd, "Started YouTube VOD watcher (" + uri + ", mode=" + engineMode + ")");
    }

    private void startLocalMp4Replay(String mp4Path, String pyExe, String modelPath, String engineMode) {
        Path dlScript = resolveDlScript("ow2_dl_pipeline.py");
        if (dlScript == null) {
            JOptionPane.showMessageDialog(frame, "Could not locate dl/ow2_dl_pipeline.py");
            return;
        }
        cfg.set("vod.python", pyExe);
        cfg.set("vod.model", modelPath);
        saveConfig();

        List<String> cmd = new java.util.ArrayList<>();
        cmd.add(pyExe.isBlank() ? "python" : pyExe);
        cmd.add(dlScript.toString());
        String[] modeParts = engineMode.split(" ");
        cmd.add("--detector");
        cmd.add(modeParts[0]);
        if (modeParts.length >= 3 && "--game".equals(modeParts[1])) {
            cmd.add("--game");
            cmd.add(modeParts[2]);
        }
        if (!modelPath.isBlank()) {
            cmd.add("--yolov8-model");
            cmd.add(modelPath);
        }
        cmd.add("--video-file");
        cmd.add(mp4Path);
        cmd.add("--sample-fps");
        cmd.add("5");
        cmd.add("--realtime");
        cmd.add("--post");
        launchVodSubprocess(cmd, "Replaying MP4 via 2-stage DL -> Bridge: " + Path.of(mp4Path).getFileName());
    }

    private void runPullVideos(String pyExe, Path videosDir, JComboBox<String> localVideosBox) {
        Path pullScript = resolveDlScript("pull_public_gameplay.py");
        if (pullScript == null) {
            JOptionPane.showMessageDialog(frame, "Could not locate dl/pull_public_gameplay.py");
            return;
        }
        List<String> cmd = List.of(pyExe.isBlank() ? "python" : pyExe, pullScript.toString(), "--skip-large");
        log("Refreshing public OW2 videos & dataset...");
        new Thread(() -> {
            try {
                ProcessBuilder pb = new ProcessBuilder(cmd);
                pb.redirectErrorStream(true);
                pb.environment().put("PYTHONUNBUFFERED", "1");
                Process p = pb.start();
                try (BufferedReader br = new BufferedReader(new InputStreamReader(p.getInputStream(), StandardCharsets.UTF_8))) {
                    String line;
                    while ((line = br.readLine()) != null) {
                        log("[pull] " + line);
                    }
                }
                p.waitFor();
                SwingUtilities.invokeLater(() -> {
                    localVideosBox.removeAllItems();
                    for (String v : listPulledVideos(videosDir)) localVideosBox.addItem(v);
                });
            } catch (Exception ex) {
                log("Pull videos failed: " + ex.getMessage());
            }
        }, "pull-videos").start();
    }

    private void runProcessVideos(String pyExe, String detectorMode, Path videosDir, Path processedDir) {
        Path script = resolveDlScript("process_videos_annotated.py");
        if (script == null) {
            JOptionPane.showMessageDialog(frame, "process_videos_annotated.py not found in prototype/dl/.");
            return;
        }
        String mode = (detectorMode != null && (detectorMode.equals("cascade") || detectorMode.equals("fast") || detectorMode.equals("yolov8s")))
                ? detectorMode
                : "cascade";
        List<String> cmd = List.of(
                pyExe.isBlank() ? "python" : pyExe,
                script.toString(),
                "--videos-dir", videosDir.toString(),
                "--output-dir", processedDir.toString(),
                "--detector", mode);
        log("Rendering annotated MP4s -> " + processedDir + " ...");
        new Thread(() -> {
            try {
                ProcessBuilder pb = new ProcessBuilder(cmd);
                pb.redirectErrorStream(true);
                pb.environment().put("PYTHONUNBUFFERED", "1");
                Process p = pb.start();
                try (BufferedReader br = new BufferedReader(new InputStreamReader(p.getInputStream(), StandardCharsets.UTF_8))) {
                    String line;
                    while ((line = br.readLine()) != null) {
                        log("[render] " + line);
                    }
                }
                int code = p.waitFor();
                log("Annotated video rendering finished (exit=" + code + ")");
            } catch (Exception ex) {
                log("Process videos failed: " + ex.getMessage());
            }
        }, "process-videos").start();
    }

    private void runOneClickPipeline(
            String pyExe,
            String detectorMode,
            String chopChoice,
            boolean harvestCrops,
            List<Path> inputs,
            Path videosDir,
            Path clipsDir,
            JComboBox<String> localVideosBox,
            JButton oneClickBtn,
            String gameId) {
        Path script = resolveDlScript("ingest_and_chop.py");
        if (script == null) {
            JOptionPane.showMessageDialog(frame, "ingest_and_chop.py not found in prototype/dl/.");
            return;
        }
        String mode = (detectorMode != null && (detectorMode.equals("cascade") || detectorMode.equals("fast") || detectorMode.equals("yolov8s")))
                ? detectorMode
                : "cascade";
        List<String> cmd = new java.util.ArrayList<>();
        cmd.add(pyExe.isBlank() ? "python" : pyExe);
        cmd.add(script.toString());
        cmd.add("--game");
        cmd.add(gameId == null || gameId.isBlank() ? "overwatch2" : gameId);
        if ("benchmark".equals(chopChoice)) {
            cmd.add("--benchmark");
        } else if ("train_policy".equals(chopChoice)) {
            cmd.add("--train-policy");
        } else {
            cmd.add("--chop-mode");
            cmd.add(chopChoice);
            cmd.add("--detector");
            cmd.add(mode);
            if ("fixed".equals(chopChoice)) {
                cmd.add("--chunk-sec");
                cmd.add("15");
            }
            if (harvestCrops) {
                cmd.add("--harvest-crops");
            }
            if (!inputs.isEmpty()) {
                cmd.add("--inputs");
                for (Path p : inputs) cmd.add(p.toString());
            }
        }
        SwingUtilities.invokeLater(() -> oneClickBtn.setText("Stop One-Click Pipeline"));
        log("Starting One-Click Ingest, Chop & Process (" + chopChoice + ")...");
        new Thread(() -> {
            try {
                ProcessBuilder pb = new ProcessBuilder(cmd);
                pb.redirectErrorStream(true);
                pb.environment().put("PYTHONUNBUFFERED", "1");
                Process p = pb.start();
                pipelineProcess = p;
                try (BufferedReader br = new BufferedReader(new InputStreamReader(p.getInputStream(), StandardCharsets.UTF_8))) {
                    String line;
                    while ((line = br.readLine()) != null) {
                        log("[pipeline] " + line);
                    }
                }
                int code = p.waitFor();
                log("One-Click pipeline finished (exit=" + code + ")");
            } catch (Exception ex) {
                log("One-Click pipeline failed: " + ex.getMessage());
            } finally {
                pipelineProcess = null;
                SwingUtilities.invokeLater(() -> {
                    oneClickBtn.setText("One-Click Ingest, Chop & Process");
                    localVideosBox.removeAllItems();
                    for (String v : listPulledVideos(videosDir, clipsDir)) localVideosBox.addItem(v);
                });
            }
        }, "one-click-pipeline").start();
    }

    private void openFolder(Path dir) {
        try {
            Files.createDirectories(dir);
            if (Desktop.isDesktopSupported()) {
                Desktop.getDesktop().open(dir.toFile());
            } else {
                log("Folder path: " + dir);
            }
        } catch (Exception ex) {
            log("Could not open folder " + dir + ": " + ex.getMessage());
        }
    }

    private void launchVodSubprocess(List<String> cmd, String startMsg) {
        ProcessBuilder pb = new ProcessBuilder(cmd);
        pb.redirectErrorStream(true);
        pb.environment().put("PYTHONUNBUFFERED", "1");
        pb.environment().put("LMGC_API", "http://127.0.0.1:" + cfg.getInt("api.port", 47821));
        pb.environment().put("LMGC_TOKEN", cfg.get("api.token"));
        try {
            Process proc = pb.start();
            vodProcess = proc;
            if (vodToggleBtn != null) vodToggleBtn.setText("Stop Watcher / Replay");
            log(startMsg);
            new Thread(() -> {
                try (BufferedReader br = new BufferedReader(
                        new InputStreamReader(proc.getInputStream(), StandardCharsets.UTF_8))) {
                    String line;
                    while ((line = br.readLine()) != null) {
                        log("[dl] " + line);
                    }
                } catch (IOException ignored) {
                    // process closed
                } finally {
                    SwingUtilities.invokeLater(() -> {
                        if (vodToggleBtn != null) vodToggleBtn.setText("2. Start 2-Stage DL Watcher (YouTube)");
                    });
                }
            }, "vod-log").start();
        } catch (IOException ex) {
            JOptionPane.showMessageDialog(frame, "Failed to launch Python watcher: " + ex.getMessage());
        }
    }

    private void stopVodWatcher() {
        Process p = vodProcess;
        vodProcess = null;
        if (p != null && p.isAlive()) {
            p.destroyForcibly();
            log("Stopped DL watcher / replay");
        }
        if (vodToggleBtn != null) {
            SwingUtilities.invokeLater(() -> vodToggleBtn.setText("2. Start 2-Stage DL Watcher (YouTube)"));
        }
    }

    private void stopAllSubprocesses() {
        stopVodWatcher();
        Process ap = audioProcess;
        audioProcess = null;
        if (ap != null && ap.isAlive()) {
            ap.destroyForcibly();
            log("Stopped Live Audio Bridge");
        }
        if (audioToggleBtn != null) {
            SwingUtilities.invokeLater(() -> audioToggleBtn.setText("Start Live Audio Bridge (WASAPI)"));
        }
        Process pp = pipelineProcess;
        pipelineProcess = null;
        if (pp != null && pp.isAlive()) {
            pp.destroyForcibly();
            log("Stopped One-Click pipeline");
        }
    }

    private void runDemoShowcase(String pyExe, Path clipsDir, Path outHtml) {
        Path script = resolveDlScript("demo_visualizer.py");
        if (script == null) {
            JOptionPane.showMessageDialog(frame, "demo_visualizer.py not found in prototype/dl/.");
            return;
        }
        List<String> cmd = List.of(
                pyExe.isBlank() ? "python" : pyExe,
                script.toString(),
                "--input", clipsDir.toString(),
                "--output", outHtml.toString());
        log("Generating interactive Demo Showcase HTML...");
        new Thread(() -> {
            try {
                ProcessBuilder pb = new ProcessBuilder(cmd);
                pb.redirectErrorStream(true);
                Process p = pb.start();
                try (BufferedReader br = new BufferedReader(new InputStreamReader(p.getInputStream(), StandardCharsets.UTF_8))) {
                    String line;
                    while ((line = br.readLine()) != null) log("[showcase] " + line);
                }
                int code = p.waitFor();
                if (code == 0 && Files.isRegularFile(outHtml) && Desktop.isDesktopSupported()) {
                    Desktop.getDesktop().browse(outHtml.toUri());
                }
            } catch (Exception ex) {
                log("Demo showcase failed: " + ex.getMessage());
            }
        }, "demo-showcase").start();
    }

    private void exportLogToFile() {
        JFileChooser fc = new JFileChooser();
        fc.setSelectedFile(new File("lmgc-session-log.txt"));
        if (fc.showSaveDialog(frame) == JFileChooser.APPROVE_OPTION && fc.getSelectedFile() != null) {
            try {
                Files.writeString(fc.getSelectedFile().toPath(), logArea.getText(), StandardCharsets.UTF_8);
                log("Exported log -> " + fc.getSelectedFile().getAbsolutePath());
            } catch (IOException ex) {
                log("Log export failed: " + ex.getMessage());
            }
        }
    }

    private void runSystemDiagnostics(String pyCmd, Path hooksFolder) {
        log("=== LMGC System Diagnostics ===");
        log("Python: " + pyCmd + " (exists=" + Files.isRegularFile(Path.of(pyCmd)) + ")");
        Path modelsDir = Path.of(System.getProperty("user.home"), "Downloads", "ow2-public-gameplay", "models");
        for (String m : new String[]{
                "ow2_fast_detector.onnx", "ow2_row_semantics.onnx",
                "ow2_causal_envelope_policy.onnx", "fortnite_predictive_envelope_policy.onnx"}) {
            Path mp = modelsDir.resolve(m);
            log("Model " + m + ": " + (Files.isRegularFile(mp) ? "OK" : "missing"));
        }
        if (Files.isDirectory(hooksFolder)) {
            try (var s = Files.list(hooksFolder)) {
                List<String> hooks = s.filter(p -> p.getFileName().toString().endsWith(".py") && !p.getFileName().toString().startsWith("_"))
                        .map(p -> p.getFileName().toString()).sorted().toList();
                log("Custom hooks (" + hooks.size() + "): " + hooks);
            } catch (IOException ex) {
                log("Custom hooks scan failed: " + ex.getMessage());
            }
        }
        log("LocalEventServer: " + (api != null && api.isRunning() ? "RUNNING on 127.0.0.1:" + cfg.getInt("api.port", 47821) : "STOPPED"));
    }

    private void createCustomHookTemplate(Path hooksFolder) {
        String slug = JOptionPane.showInputDialog(frame, "Enter hook slug (lowercase letters, digits, underscores):", "my_custom");
        if (slug == null) return;
        slug = slug.trim().toLowerCase(Locale.ROOT);
        if (!slug.matches("[a-z][a-z0-9_]{1,24}")) {
            JOptionPane.showMessageDialog(frame, "Invalid slug. Use [a-z][a-z0-9_]{1,24}.");
            return;
        }
        try {
            Files.createDirectories(hooksFolder);
            Path target = hooksFolder.resolve(slug + "_hook.py");
            if (Files.exists(target)) {
                JOptionPane.showMessageDialog(frame, "Already exists: " + target.getFileName());
                return;
            }
            String tpl = """
                    from __future__ import annotations
                    from typing import Any, Sequence
                    import numpy as np
                    from hud_hooks import BaseHudHook, HookDetection, crop_norm

                    class CustomUserHook(BaseHudHook):
                        name = "%s"
                        event_type = "elimination"
                        roi_norm = (0.40, 0.40, 0.60, 0.60)
                        cooldown_sec = 3.0
                        confirm_frames = 2

                        def inspect(self, frame_rgb: np.ndarray, *, timestamp_sec: float, killfeed_emissions: Sequence[Any] = ()) -> HookDetection:
                            _crop = crop_norm(frame_rgb, self.roi_norm)
                            return HookDetection(self.name, self.event_type, self.roi_norm, 0.0, False, {})

                    def register_hook() -> BaseHudHook:
                        return CustomUserHook()
                    """.formatted(slug);
            Files.writeString(target, tpl, StandardCharsets.UTF_8);
            log("Created custom hook template: " + target);
        } catch (IOException ex) {
            log("Failed creating custom hook: " + ex.getMessage());
        }
    }

    private JComponent integrationsTabImpl() {
        JPanel p = form();
        JTextField port = new JTextField(cfg.get("api.port"), 6);
        JTextField token = new JTextField(cfg.get("api.token"), 34);
        token.setEditable(false);
        JButton copy = new JButton("Copy token");
        copy.addActionListener(e -> Toolkit.getDefaultToolkit().getSystemClipboard().setContents(new StringSelection(token.getText()), null));
        JButton startStop = new JButton(api.isRunning() ? "Stop API" : "Start API");
        startStop.addActionListener(e -> {
            if (api.isRunning()) {
                api.stop();
                cfg.set("api.autostart", false);
            } else {
                try {
                    cfg.set("api.port", Integer.parseInt(port.getText().trim()));
                } catch (NumberFormatException ex) {
                    log("bad port");
                    return;
                }
                startApi();
                cfg.set("api.autostart", true);
            }
            saveConfig();
            startStop.setText(api.isRunning() ? "Stop API" : "Start API");
        });
        JPanel tokRow = new JPanel(new FlowLayout(FlowLayout.LEFT, 0, 0));
        tokRow.add(token);
        tokRow.add(copy);

        String defPy = cfg.get("vod.python");
        if (defPy == null || defPy.isBlank()) {
            defPy = detectDefaultPath("python",
                    System.getProperty("user.home") + "\\Downloads\\ow2-killfeed-baseline\\.venv\\Scripts\\python.exe");
        }
        String pyCmd = defPy;

        audioToggleBtn = new JButton("Start Live Audio Bridge (WASAPI)");
        audioToggleBtn.addActionListener(e -> {
            if (audioProcess != null && audioProcess.isAlive()) {
                Process ap = audioProcess;
                audioProcess = null;
                ap.destroyForcibly();
                audioToggleBtn.setText("Start Live Audio Bridge (WASAPI)");
                log("Stopped Live Audio Bridge");
                return;
            }
            Path script = resolveDlScript("live_audio_bridge.py");
            if (script == null) {
                JOptionPane.showMessageDialog(frame, "live_audio_bridge.py not found in prototype/dl/.");
                return;
            }
            ProcessBuilder pb = new ProcessBuilder(pyCmd, script.toString(), "--live");
            pb.redirectErrorStream(true);
            pb.environment().put("PYTHONUNBUFFERED", "1");
            pb.environment().put("LMGC_API", "http://127.0.0.1:" + cfg.getInt("api.port", 47821));
            pb.environment().put("LMGC_TOKEN", cfg.get("api.token"));
            try {
                Process proc = pb.start();
                audioProcess = proc;
                audioToggleBtn.setText("Stop Live Audio Bridge");
                log("Started Live Audio Bridge (WASAPI -> LocalEventServer)");
                new Thread(() -> {
                    try (BufferedReader br = new BufferedReader(new InputStreamReader(proc.getInputStream(), StandardCharsets.UTF_8))) {
                        String line;
                        while ((line = br.readLine()) != null) log("[audio] " + line);
                    } catch (IOException ignored) {
                        // closed
                    } finally {
                        SwingUtilities.invokeLater(() -> audioToggleBtn.setText("Start Live Audio Bridge (WASAPI)"));
                    }
                }, "audio-bridge").start();
            } catch (IOException ex) {
                log("Failed to start Live Audio Bridge: " + ex.getMessage());
            }
        });

        JButton testWavBtn = new JButton("Test Offline WAV -> Bridge...");
        testWavBtn.addActionListener(e -> {
            JFileChooser fc = new JFileChooser();
            if (fc.showOpenDialog(frame) == JFileChooser.APPROVE_OPTION && fc.getSelectedFile() != null) {
                Path script = resolveDlScript("live_audio_bridge.py");
                if (script != null) {
                    launchVodSubprocess(
                            List.of(pyCmd, script.toString(), "--wav-file", fc.getSelectedFile().getAbsolutePath()),
                            "Running offline WAV audio bridge on " + fc.getSelectedFile().getName());
                }
            }
        });

        Path customHooksDir = resolveRelativeScript("dl/hooks_custom/__init__.py", "prototype/dl/hooks_custom/__init__.py", "../dl/hooks_custom/__init__.py");
        Path hooksFolder = customHooksDir != null ? customHooksDir.getParent() : Path.of("prototype/dl/hooks_custom").toAbsolutePath();
        JButton openHooksBtn = new JButton("Open Custom Hooks Folder");
        openHooksBtn.addActionListener(e -> openFolder(hooksFolder));

        JButton selfTestApiBtn = new JButton("Test Local API (/status + /stats)");
        selfTestApiBtn.addActionListener(e -> new Thread(() -> {
            try {
                int pNum = cfg.getInt("api.port", 47821);
                var client = java.net.http.HttpClient.newHttpClient();
                var req = java.net.http.HttpRequest.newBuilder(URI.create("http://127.0.0.1:" + pNum + "/stats"))
                        .header("X-LMGC-Token", cfg.get("api.token"))
                        .GET().build();
                var resp = client.send(req, java.net.http.HttpResponse.BodyHandlers.ofString());
                log("[api-test] GET /stats -> HTTP " + resp.statusCode() + " " + resp.body());
            } catch (Exception ex) {
                log("[api-test] failed: " + ex.getMessage());
            }
        }, "api-selftest").start());

        JButton diagBtn = new JButton("System Diagnostics");
        diagBtn.addActionListener(e -> runSystemDiagnostics(pyCmd, hooksFolder));

        JButton newHookBtn = new JButton("New Custom Hook...");
        newHookBtn.addActionListener(e -> createCustomHookTemplate(hooksFolder));

        JPanel launchRow = new JPanel(new FlowLayout(FlowLayout.LEFT, 6, 0));
        launchRow.add(audioToggleBtn);
        launchRow.add(testWavBtn);
        launchRow.add(openHooksBtn);
        launchRow.add(selfTestApiBtn);

        JPanel diagRow = new JPanel(new FlowLayout(FlowLayout.LEFT, 6, 0));
        diagRow.add(diagBtn);
        diagRow.add(newHookBtn);

        row(p, 0, "Local API port:", port);
        row(p, 1, "Token:", tokRow);
        row(p, 2, "", startStop);
        row(p, 3, "Launch Center:", launchRow);
        row(p, 4, "Diagnostics:", diagRow);
        JTextArea doc = new JTextArea("""
                Loopback-only HTTP API for external detectors (your deep-learning screen model, AutoHotkey, Stream Deck, log tailers).
                All requests need header  X-LMGC-Token: <token>.   Events still require ARM and pass every safety cap.

                PowerShell:
                  Invoke-RestMethod -Method Post -Uri http://127.0.0.1:%1$s/event -Headers @{'X-LMGC-Token'='%2$s'} `
                     -ContentType 'application/json' -Body '{"type":"elimination","confidence":0.93,"source":"dl-model"}'

                Python (your screen model):
                  requests.post("http://127.0.0.1:%1$s/event", headers={"X-LMGC-Token": TOKEN},
                                json={"type": "elimination", "confidence": float(p), "source": "dl-model"}, timeout=1)

                Global emergency stop hotkey (AutoHotkey v2) - works while the game has focus:
                  F12:: Run 'curl -s -X POST -H "X-LMGC-Token: %2$s" http://127.0.0.1:%1$s/estop',, "Hide"

                Endpoints: POST /event, POST /estop, GET /status.  See prototype/integrations/ for ready-made scripts.
                """.formatted(cfg.get("api.port"), cfg.get("api.token")));
        doc.setEditable(false);
        doc.setFont(new Font(Font.MONOSPACED, Font.PLAIN, 12));
        GridBagConstraints c = new GridBagConstraints();
        c.gridy = 5;
        c.gridx = 0;
        c.gridwidth = 2;
        c.fill = GridBagConstraints.BOTH;
        c.weightx = 1;
        c.weighty = 1;
        c.insets = new Insets(12, 4, 4, 4);
        p.add(new JScrollPane(doc), c);
        return p;
    }

    private void startApi() {
        try {
            api.start(cfg.getInt("api.port", 47821));
        } catch (IOException ex) {
            log("Local API failed to start: " + ex.getMessage());
        }
    }

    // ------------------------------------------------------------------ helpers

    private void refreshStatus() {
        boolean uncertain = gov.isUncertain();
        boolean armed = gov.isArmed();
        if (uncertain) {
            armLbl.setText("SESSION UNCERTAIN - verify toy stopped, then click Recover Session");
            armLbl.setForeground(new Color(180, 0, 0));
        } else {
            armLbl.setText(armed ? "ARMED - events will trigger the device" : "DISARMED - nothing will be sent");
            armLbl.setForeground(armed ? new Color(200, 90, 0) : new Color(0, 120, 0));
        }
        armBtn.setText(armed ? "DISARM" : "ARM");
        armBtn.setEnabled(!uncertain);
        recoverBtn.setVisible(uncertain);
        DeviceTransport.Health h = gov.lastHealth();
        deviceLbl.setText("Device: " + gov.transport().describe() + "  |  " + (gov.isHealthy() ? "READY" : "not ready")
                + " (" + h.detail() + ")");
        var st = gov.stats();
        int acc = st.getOrDefault(Governor.Decision.ACCEPTED, 0);
        int cd = st.getOrDefault(Governor.Decision.COOLDOWN, 0);
        int dup = st.getOrDefault(Governor.Decision.DUPLICATE, 0);
        int lc = st.getOrDefault(Governor.Decision.LOW_CONFIDENCE, 0);
        int blk = st.getOrDefault(Governor.Decision.DISARMED, 0)
                + st.getOrDefault(Governor.Decision.DEVICE_UNHEALTHY, 0)
                + st.getOrDefault(Governor.Decision.SESSION_UNCERTAIN, 0)
                + st.getOrDefault(Governor.Decision.MAPPING_DISABLED, 0);
        telemetryLbl.setText("Accepted: " + acc + " | Cooldown: " + cd + " | Duplicate: " + dup
                + " | LowConf: " + lc + " | Blocked: " + blk + " | Queue: " + gov.pending()
                + " | API: " + (api != null && api.isRunning() ? "ON" : "OFF"));
        if (!armed || uncertain) {
            pulseBar.setValue(0);
            pulseBar.setString("Idle");
        }
    }

    private void confirmRecoverSession() {
        new Thread(() -> {
            var res = gov.recoverUncertainSession(outcomes -> {
                final boolean[] ok = {false};
                try {
                    SwingUtilities.invokeAndWait(() -> {
                        StringBuilder sb = new StringBuilder("Previous command delivery was uncertain:\n\n");
                        for (var o : outcomes) {
                            sb.append("• ").append(o.commandId()).append(" (").append(o.kind())
                              .append(") — ").append(o.reasonCode()).append("\n");
                        }
                        sb.append("\nConfirm the physical toy is stopped and re-enable arming?");
                        ok[0] = JOptionPane.showConfirmDialog(frame, sb.toString(),
                                "Recover Uncertain Session", JOptionPane.YES_NO_OPTION,
                                JOptionPane.WARNING_MESSAGE) == JOptionPane.YES_OPTION;
                    });
                } catch (Exception ignored) {
                    ok[0] = false;
                }
                return ok[0];
            });
            if (!res.recovered()) {
                SwingUtilities.invokeLater(() -> JOptionPane.showMessageDialog(
                        frame, "Recovery not completed: " + res.rejection()));
            }
        }, "recover").start();
    }

    private void log(String msg) {
        String line = LocalTime.now().format(TS) + "  " + msg + "\n";
        SwingUtilities.invokeLater(() -> {
            logArea.append(line);
            if (logArea.getLineCount() > 2000) {
                try {
                    logArea.replaceRange("", 0, logArea.getLineEndOffset(500));
                } catch (javax.swing.text.BadLocationException ignored) {
                    // ignore
                }
            }
            logArea.setCaretPosition(logArea.getDocument().getLength());
        });
    }

    private void saveConfig() {
        mapping.saveTo(cfg.props);
        try {
            cfg.save();
        } catch (IOException e) {
            log("Could not save config: " + e.getMessage());
        }
    }

    private void saveRules() {
        try {
            cfg.saveRules(watcher.rules());
        } catch (IOException e) {
            log("Could not save rules: " + e.getMessage());
        }
    }

    private void shutdown() {
        stopAllSubprocesses();
        watcher.stop();
        gov.disarm("exit");
        try {
            gov.transport().stop(); // best-effort final Stop, synchronous (5 s timeout)
        } catch (IOException | RuntimeException ignored) {
            // nothing more we can do
        }
        api.stop();
        saveConfig();
        System.exit(0);
    }

    private static final class RulesModel extends AbstractTableModel {
        private final List<ScreenWatcher.Rule> rules;
        private final String[] cols = {"Name", "Event", "Region (x,y,w,h)", "Threshold", "Live score", "Peak"};

        RulesModel(List<ScreenWatcher.Rule> rules) {
            this.rules = rules;
        }

        @Override
        public int getRowCount() {
            return rules.size();
        }

        @Override
        public int getColumnCount() {
            return cols.length;
        }

        @Override
        public String getColumnName(int c) {
            return cols[c];
        }

        @Override
        public Class<?> getColumnClass(int c) {
            return c == 3 ? Double.class : String.class;
        }

        @Override
        public boolean isCellEditable(int r, int c) {
            return c == 3;
        }

        @Override
        public Object getValueAt(int row, int c) {
            if (row >= rules.size()) return "";
            ScreenWatcher.Rule r = rules.get(row);
            return switch (c) {
                case 0 -> r.name;
                case 1 -> r.eventType;
                case 2 -> r.region.x + "," + r.region.y + "," + r.region.width + "," + r.region.height;
                case 3 -> r.threshold;
                case 4 -> String.format("%.2f", r.lastScore());
                default -> String.format("%.2f", r.peakScore());
            };
        }

        @Override
        public void setValueAt(Object v, int row, int c) {
            if (c == 3 && v instanceof Double d) {
                ScreenWatcher.Rule r = rules.get(row);
                r.threshold = Math.max(0.3, Math.min(0.99, d));
                r.release = Math.max(0, r.threshold - 0.2);
            }
        }
    }
}
