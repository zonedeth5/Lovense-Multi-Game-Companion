package lmgc;

import java.awt.Graphics2D;
import java.awt.RenderingHints;
import java.awt.image.BufferedImage;

/**
 * Zero-dependency visual matcher: zero-mean normalized cross-correlation over a downscaled
 * RGB grid, with a small translation search so a few pixels of HUD jitter still match.
 * Score is in [0,1] (negative correlation clamps to 0).
 *
 * This is the baseline / fallback detector. The project's own deep-learning screen model
 * plugs in through LocalEventServer (POST /event) and does not need to live in this JVM.
 */
public final class TemplateDetector {
    public static final int MAX_GRID = 48;
    public static final int SHIFT = 2; // grid cells searched in each direction

    /** Prepared template: grid size plus zero-mean, unit-norm feature vector. */
    public record Prepared(int w, int h, float[] vec) {}

    public static Prepared prepare(BufferedImage template) {
        int[] wh = gridSize(template.getWidth(), template.getHeight());
        float[] v = features(scale(template, wh[0], wh[1]), 0, 0, wh[0], wh[1]);
        normalize(v);
        return new Prepared(wh[0], wh[1], v);
    }

    static int[] gridSize(int w, int h) {
        double s = Math.min(1.0, (double) MAX_GRID / Math.max(w, h));
        return new int[] {Math.max(4, (int) Math.round(w * s)), Math.max(4, (int) Math.round(h * s))};
    }

    /** Score a live crop (same size/region as the template capture) against a prepared template. */
    public static double score(Prepared t, BufferedImage crop) {
        BufferedImage padded = scale(crop, t.w() + 2 * SHIFT, t.h() + 2 * SHIFT);
        // centre scale keeps alignment; search shifts around it
        BufferedImage exact = scale(crop, t.w(), t.h());
        double best = dot(t.vec(), normalized(features(exact, 0, 0, t.w(), t.h())));
        for (int dy = 0; dy <= 2 * SHIFT; dy++) {
            for (int dx = 0; dx <= 2 * SHIFT; dx++) {
                float[] f = normalized(features(padded, dx, dy, t.w(), t.h()));
                best = Math.max(best, dot(t.vec(), f));
            }
        }
        return Math.max(0.0, Math.min(1.0, best));
    }

    private static float[] normalized(float[] v) {
        normalize(v);
        return v;
    }

    private static double dot(float[] a, float[] b) {
        double s = 0;
        for (int i = 0; i < a.length; i++) s += a[i] * b[i];
        return s;
    }

    private static float[] features(BufferedImage img, int ox, int oy, int w, int h) {
        float[] v = new float[w * h * 3];
        int i = 0;
        for (int y = 0; y < h; y++) {
            for (int x = 0; x < w; x++) {
                int rgb = img.getRGB(ox + x, oy + y);
                v[i++] = (rgb >> 16) & 0xff;
                v[i++] = (rgb >> 8) & 0xff;
                v[i++] = rgb & 0xff;
            }
        }
        return v;
    }

    /** Zero-mean, unit L2 norm. A flat image becomes all zeros (scores 0 against anything). */
    private static void normalize(float[] v) {
        double mean = 0;
        for (float f : v) mean += f;
        mean /= v.length;
        double ss = 0;
        for (int i = 0; i < v.length; i++) {
            v[i] -= (float) mean;
            ss += v[i] * v[i];
        }
        double n = Math.sqrt(ss);
        if (n < 1e-3) {
            java.util.Arrays.fill(v, 0f);
            return;
        }
        for (int i = 0; i < v.length; i++) v[i] /= (float) n;
    }

    static BufferedImage scale(BufferedImage src, int w, int h) {
        BufferedImage out = new BufferedImage(w, h, BufferedImage.TYPE_INT_RGB);
        Graphics2D g = out.createGraphics();
        g.setRenderingHint(RenderingHints.KEY_INTERPOLATION, RenderingHints.VALUE_INTERPOLATION_BILINEAR);
        g.setRenderingHint(RenderingHints.KEY_RENDERING, RenderingHints.VALUE_RENDER_QUALITY);
        g.drawImage(src, 0, 0, w, h, null);
        g.dispose();
        return out;
    }
}
