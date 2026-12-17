package lmgc;

import java.awt.Color;
import java.awt.Font;
import java.awt.GraphicsEnvironment;
import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JComponent;
import javax.swing.JLabel;
import javax.swing.JTable;
import javax.swing.JTextArea;
import javax.swing.UIManager;
import javax.swing.border.Border;

/**
 * Cohesive Dark Slate UI palette and Swing styling helpers.
 * Zero third-party dependencies and safe under headless CI environments.
 */
public final class UiTheme {
    public static final Color BG_WINDOW = new Color(0x12, 0x16, 0x1F);
    public static final Color BG_SURFACE = new Color(0x1B, 0x22, 0x30);
    public static final Color BG_INPUT = new Color(0x24, 0x2D, 0x3F);
    public static final Color FG_PRIMARY = new Color(0xE8, 0xEE, 0xF5);
    public static final Color FG_MUTED = new Color(0x94, 0xA3, 0xB8);
    public static final Color ACCENT_PINK = new Color(0xFF, 0x3B, 0x6B);
    public static final Color ACCENT_CYAN = new Color(0x38, 0xBD, 0xF8);
    public static final Color DANGER_RED = new Color(0xDC, 0x26, 0x26);
    public static final Color OK_GREEN = new Color(0x10, 0xB9, 0x81);
    public static final Color WARN_AMBER = new Color(0xF5, 0x9E, 0x0B);
    public static final Color BORDER = new Color(0x2F, 0x3B, 0x52);

    private UiTheme() {
    }

    public static void apply(boolean darkMode) {
        if (GraphicsEnvironment.isHeadless()) {
            return;
        }
        try {
            if (!darkMode) {
                UIManager.setLookAndFeel(UIManager.getSystemLookAndFeelClassName());
                return;
            }
            UIManager.setLookAndFeel(UIManager.getCrossPlatformLookAndFeelClassName());
        } catch (Exception ignored) {
            return;
        }
        UIManager.put("Panel.background", BG_WINDOW);
        UIManager.put("Panel.foreground", FG_PRIMARY);
        UIManager.put("Label.foreground", FG_PRIMARY);
        UIManager.put("CheckBox.background", BG_WINDOW);
        UIManager.put("CheckBox.foreground", FG_PRIMARY);
        UIManager.put("TabbedPane.background", BG_SURFACE);
        UIManager.put("TabbedPane.foreground", FG_PRIMARY);
        UIManager.put("TabbedPane.selected", BG_INPUT);
        UIManager.put("TabbedPane.contentAreaColor", BG_WINDOW);
        UIManager.put("TextField.background", BG_INPUT);
        UIManager.put("TextField.foreground", FG_PRIMARY);
        UIManager.put("TextField.caretForeground", ACCENT_CYAN);
        UIManager.put("TextArea.background", BG_SURFACE);
        UIManager.put("TextArea.foreground", FG_PRIMARY);
        UIManager.put("ComboBox.background", BG_INPUT);
        UIManager.put("ComboBox.foreground", FG_PRIMARY);
        UIManager.put("Spinner.background", BG_INPUT);
        UIManager.put("Spinner.foreground", FG_PRIMARY);
        UIManager.put("Table.background", BG_SURFACE);
        UIManager.put("Table.foreground", FG_PRIMARY);
        UIManager.put("Table.gridColor", BORDER);
        UIManager.put("Table.selectionBackground", BG_INPUT);
        UIManager.put("Table.selectionForeground", ACCENT_CYAN);
        UIManager.put("TableHeader.background", BG_INPUT);
        UIManager.put("TableHeader.foreground", FG_PRIMARY);
        UIManager.put("ScrollPane.background", BG_WINDOW);
        UIManager.put("Viewport.background", BG_SURFACE);
        UIManager.put("Button.background", BG_INPUT);
        UIManager.put("Button.foreground", FG_PRIMARY);
        UIManager.put("OptionPane.background", BG_SURFACE);
        UIManager.put("OptionPane.messageForeground", FG_PRIMARY);
        UIManager.put("ProgressBar.background", BG_INPUT);
        UIManager.put("ProgressBar.foreground", ACCENT_PINK);
    }

    public static Border cardBorder(String title) {
        Border line = BorderFactory.createLineBorder(BORDER, 1);
        if (title == null || title.isBlank()) {
            return BorderFactory.createCompoundBorder(line, BorderFactory.createEmptyBorder(6, 8, 6, 8));
        }
        return BorderFactory.createTitledBorder(line, title, 0, 0, new Font(Font.SANS_SERIF, Font.BOLD, 12), ACCENT_CYAN);
    }

    public static void styleSurface(JComponent c, boolean darkMode) {
        if (!darkMode) return;
        c.setBackground(BG_SURFACE);
        c.setForeground(FG_PRIMARY);
        c.setOpaque(true);
    }

    public static void styleButton(JButton b, boolean darkMode) {
        if (!darkMode) return;
        b.setBackground(BG_INPUT);
        b.setForeground(FG_PRIMARY);
        b.setFocusPainted(false);
        b.setOpaque(true);
    }

    public static void stylePrimaryButton(JButton b, boolean darkMode) {
        if (!darkMode) return;
        b.setBackground(ACCENT_PINK);
        b.setForeground(Color.WHITE);
        b.setFocusPainted(false);
        b.setOpaque(true);
    }

    public static void styleDangerButton(JButton b) {
        b.setBackground(DANGER_RED);
        b.setForeground(Color.WHITE);
        b.setFocusPainted(false);
        b.setOpaque(true);
    }

    public static void styleTable(JTable t, boolean darkMode) {
        t.setRowHeight(24);
        if (!darkMode) return;
        t.setBackground(BG_SURFACE);
        t.setForeground(FG_PRIMARY);
        t.setGridColor(BORDER);
        t.getTableHeader().setBackground(BG_INPUT);
        t.getTableHeader().setForeground(FG_PRIMARY);
    }

    public static void styleTextArea(JTextArea ta, boolean darkMode) {
        if (!darkMode) return;
        ta.setBackground(BG_SURFACE);
        ta.setForeground(FG_PRIMARY);
        ta.setCaretColor(ACCENT_CYAN);
    }

    public static void styleBadge(JLabel lbl, Color fg) {
        lbl.setForeground(fg);
        lbl.setFont(lbl.getFont().deriveFont(Font.BOLD));
    }
}
