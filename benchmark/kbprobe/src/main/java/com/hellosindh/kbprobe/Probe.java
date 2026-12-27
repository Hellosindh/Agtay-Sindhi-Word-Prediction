package com.hellosindh.kbprobe;

import android.accessibilityservice.AccessibilityServiceInfo;
import android.app.Instrumentation;
import android.app.UiAutomation;
import android.content.Intent;
import android.graphics.Rect;
import android.os.Bundle;
import android.os.ParcelFileDescriptor;
import android.util.Base64;
import android.view.accessibility.AccessibilityNodeInfo;
import android.view.accessibility.AccessibilityWindowInfo;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Test-only: sets text in its own box and reads the keyboard's suggestion strip through accessibility. */
public class Probe extends Instrumentation {
    Bundle args;
    UiAutomation ua;

    @Override public void onCreate(Bundle a) { super.onCreate(a); args = a; start(); }

    String shell(String cmd) throws IOException {
        ParcelFileDescriptor pfd = ua.executeShellCommand(cmd);
        try (InputStream in = new ParcelFileDescriptor.AutoCloseInputStream(pfd)) {
            ByteArrayOutputStream bo = new ByteArrayOutputStream(); byte[] buf = new byte[65536]; int n;
            while ((n = in.read(buf)) > 0) bo.write(buf, 0, n);
            return bo.toString("UTF-8");
        }
    }

    void collect(AccessibilityNodeInfo n, int ylo, int yhi, List<String> out) {
        if (n == null) return;
        CharSequence t = n.getText(); if (t == null || t.length() == 0) t = n.getContentDescription();
        Rect r = new Rect(); n.getBoundsInScreen(r);
        if (t != null && t.length() > 0 && r.centerY() >= ylo && r.centerY() <= yhi)
            out.add(r.centerX() + "," + r.centerY() + "|" + t.toString().replace('\n', ' ').replace('\t', ' '));
        if (r.bottom < ylo || r.top > yhi) return;   // subtree is outside the suggestion band
        for (int i = 0; i < n.getChildCount(); i++) collect(n.getChild(i), ylo, yhi, out);
    }

    List<String> read(int ylo, int yhi) {
        List<String> out = new ArrayList<>();
        if (android.os.Build.VERSION.SDK_INT >= 34) ua.clearCache();
        for (AccessibilityWindowInfo w : ua.getWindows())
            if (w.getType() == AccessibilityWindowInfo.TYPE_INPUT_METHOD) collect(w.getRoot(), ylo, yhi, out);
        return out;
    }

    @Override public void onStart() {
        super.onStart();
        Bundle res = new Bundle();
        try {
            ua = getUiAutomation(UiAutomation.FLAG_DONT_SUPPRESS_ACCESSIBILITY_SERVICES);
            AccessibilityServiceInfo info = ua.getServiceInfo();
            info.flags |= AccessibilityServiceInfo.FLAG_RETRIEVE_INTERACTIVE_WINDOWS | AccessibilityServiceInfo.FLAG_INCLUDE_NOT_IMPORTANT_VIEWS;
            ua.setServiceInfo(info);
            Intent i = new Intent(getTargetContext(), ProbeActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            ProbeActivity act = (ProbeActivity) startActivitySync(i);
            int ylo = Integer.parseInt(args.getString("ylo", "0")), yhi = Integer.parseInt(args.getString("yhi", "99999"));
            long minWait = Long.parseLong(args.getString("minwait", "250"));
            String[] lines = shell("cat " + args.getString("items", "/data/local/tmp/kbprobe_items.txt")).split("\n");
            int from = Integer.parseInt(args.getString("from", "0"));
            for (int k = 0; k < 50 && read(0, 99999).isEmpty(); k++) Thread.sleep(100);
            File outF = new File(getTargetContext().getFilesDir(), args.getString("out", "out.txt"));
            try (Writer wr = new OutputStreamWriter(new FileOutputStream(outF, from > 0), StandardCharsets.UTF_8)) {
                List<String> prevItem = null;
                for (int idx = from; idx < lines.length; idx++) {
                    if (lines[idx].trim().isEmpty()) continue;
                    final String t = new String(Base64.decode(lines[idx].trim(), Base64.DEFAULT), StandardCharsets.UTF_8);
                    runOnMainSync(() -> act.setText(t));
                    long t0 = System.currentTimeMillis(); List<String> last = null; int stable = 0; List<String> cur;
                    while (true) {
                        Thread.sleep(70);
                        cur = read(ylo, yhi);
                        stable = cur.equals(last) ? stable + 1 : 0; last = cur;
                        long el = System.currentTimeMillis() - t0;
                        if (el >= minWait && stable >= 3 && (!cur.equals(prevItem) || el >= 1200)) break;
                        if (el > 3000) break;
                    }
                    prevItem = cur;
                    wr.write(idx + "\t" + (System.currentTimeMillis() - t0) + "\t" + String.join("\t", cur) + "\n");
                    if (idx % 50 == 0) wr.flush();
                }
            }
            res.putString("result", "ok");
            finish(0, res);
        } catch (Throwable e) {
            res.putString("result", "error " + e);
            finish(1, res);
        }
    }
}
