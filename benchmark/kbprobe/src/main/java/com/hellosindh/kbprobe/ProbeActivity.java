package com.hellosindh.kbprobe;

import android.app.Activity;
import android.os.Bundle;
import android.text.InputType;
import android.view.Gravity;
import android.view.inputmethod.InputMethodManager;
import android.widget.EditText;
import android.widget.LinearLayout;

public class ProbeActivity extends Activity {
    EditText edit;
    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        LinearLayout l = new LinearLayout(this);
        l.setOrientation(LinearLayout.VERTICAL);
        l.setGravity(Gravity.TOP);
        edit = new EditText(this);
        edit.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_AUTO_CORRECT);
        edit.setTextSize(20);
        l.addView(edit, new LinearLayout.LayoutParams(-1, -2));
        setContentView(l);
        edit.requestFocus();
    }
    @Override public void onWindowFocusChanged(boolean f) {
        super.onWindowFocusChanged(f);
        if (f) edit.post(() -> getSystemService(InputMethodManager.class).showSoftInput(edit, 0));
    }
    void setText(String t) { edit.setText(t); edit.setSelection(t.length()); }
}
