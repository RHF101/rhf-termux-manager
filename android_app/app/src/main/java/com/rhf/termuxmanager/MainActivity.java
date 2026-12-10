package com.rhf.termuxmanager;

import android.app.Activity;
import android.os.Bundle;
import android.widget.TextView;

public class MainActivity extends Activity {
  @Override public void onCreate(Bundle state) {
    super.onCreate(state);
    TextView view = new TextView(this);
    view.setText("RHF Termux Manager\\nProject-owned APK template");
    view.setTextSize(20);
    view.setPadding(32, 32, 32, 32);
    setContentView(view);
  }
}
