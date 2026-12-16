package lmgc;

import java.awt.BasicStroke;
import java.awt.BorderLayout;
import java.awt.Color;
import java.awt.Dimension;
import java.awt.FlowLayout;
import java.awt.Graphics;
import java.awt.Graphics2D;
import java.awt.Point;
import java.awt.Rectangle;
import java.awt.Toolkit;
import java.awt.Window;
import java.awt.event.MouseAdapter;
import java.awt.event.MouseEvent;
import java.awt.image.BufferedImage;
import javax.swing.JButton;
import javax.swing.JDialog;
import javax.swing.JLabel;
import javax.swing.JPanel;

/** Modal dialog: drag a rectangle on a screenshot; returns it in image pixel coordinates. */
final class RegionSelectDialog extends JDialog {
    private final BufferedImage image;
    private final double scale;
    private Point start;
    private Rectangle viewRect;
    private Rectangle result;

    private RegionSelectDialog(Window owner, BufferedImage image) {
        super(owner, "Drag a box around the HUD element (e.g. elimination icon), then OK", ModalityType.APPLICATION_MODAL);
        this.image = image;
        Dimension screen = Toolkit.getDefaultToolkit().getScreenSize();
        double maxW = screen.width * 0.85;
        double maxH = screen.height * 0.75;
        this.scale = Math.min(1.0, Math.min(maxW / image.getWidth(), maxH / image.getHeight()));
        int vw = (int) (image.getWidth() * scale);
        int vh = (int) (image.getHeight() * scale);

        JLabel info = new JLabel(" ");
        JPanel canvas = new JPanel() {
            @Override
            protected void paintComponent(Graphics g) {
                super.paintComponent(g);
                g.drawImage(image, 0, 0, vw, vh, null);
                if (viewRect != null) {
                    Graphics2D g2 = (Graphics2D) g;
                    g2.setColor(new Color(0, 255, 120));
                    g2.setStroke(new BasicStroke(2f));
                    g2.draw(viewRect);
                }
            }
        };
        canvas.setPreferredSize(new Dimension(vw, vh));
        MouseAdapter ma = new MouseAdapter() {
            @Override
            public void mousePressed(MouseEvent e) {
                start = e.getPoint();
                viewRect = new Rectangle(start);
                canvas.repaint();
            }

            @Override
            public void mouseDragged(MouseEvent e) {
                if (start == null) return;
                viewRect = new Rectangle(start);
                viewRect.add(e.getPoint());
                Rectangle r = toImage(viewRect);
                info.setText(String.format("  region x=%d y=%d w=%d h=%d (image px)", r.x, r.y, r.width, r.height));
                canvas.repaint();
            }
        };
        canvas.addMouseListener(ma);
        canvas.addMouseMotionListener(ma);

        JButton ok = new JButton("OK");
        ok.addActionListener(e -> {
            if (viewRect != null) {
                Rectangle r = toImage(viewRect).intersection(new Rectangle(0, 0, image.getWidth(), image.getHeight()));
                if (r.width >= 4 && r.height >= 4) result = r;
            }
            dispose();
        });
        JButton cancel = new JButton("Cancel");
        cancel.addActionListener(e -> dispose());
        JPanel south = new JPanel(new BorderLayout());
        south.add(info, BorderLayout.CENTER);
        JPanel btns = new JPanel(new FlowLayout(FlowLayout.RIGHT));
        btns.add(ok);
        btns.add(cancel);
        south.add(btns, BorderLayout.EAST);

        getContentPane().add(canvas, BorderLayout.CENTER);
        getContentPane().add(south, BorderLayout.SOUTH);
        pack();
        setLocationRelativeTo(owner);
    }

    private Rectangle toImage(Rectangle v) {
        return new Rectangle((int) Math.round(v.x / scale), (int) Math.round(v.y / scale),
                (int) Math.round(v.width / scale), (int) Math.round(v.height / scale));
    }

    static Rectangle select(Window owner, BufferedImage image) {
        RegionSelectDialog d = new RegionSelectDialog(owner, image);
        d.setVisible(true);
        return d.result;
    }
}
