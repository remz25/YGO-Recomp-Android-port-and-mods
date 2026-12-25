package fan.ygorecomp;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.widget.TextView;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.util.zip.CRC32;

/**
 * Takes over the boss music file the player made from their own ROM: opened or shared from another app, or picked here after a long
 * press on the app's icon. It is checked and copied to files/music, where native/boss_music.cpp reads it. Nothing else is touched.
 */
public final class BossMusicActivity extends Activity {
    private static final int PICK = 1;
    private static final int MOST = 32 * 1024 * 1024;
    private TextView text;

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        int space = Math.round(24 * getResources().getDisplayMetrics().density);
        text = new TextView(this);
        text.setPadding(space, space, space, space);
        text.setTextSize(17);
        setContentView(text);
        setFinishOnTouchOutside(true);
        text.setOnClickListener(view -> finish());
        if (state == null) begin(getIntent());
        else text.setText("Tap to close.");
    }

    @Override protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        begin(intent);
    }

    @SuppressWarnings("deprecation")
    private void begin(Intent intent) {
        Uri file = Intent.ACTION_SEND.equals(intent.getAction()) ? (Uri) intent.getParcelableExtra(Intent.EXTRA_STREAM) : intent.getData();
        if (file != null) {
            take(file);
            return;
        }
        text.setText("Choose your boss music file (it ends in .wctmusic).");
        try {
            startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*"), PICK);
        } catch (ActivityNotFoundException error) {
            text.setText("This phone has no file picker. Open the file from your files app instead.");
        }
    }

    @Override protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request, result, data);
        if (request != PICK) return;
        if (result == RESULT_OK && data != null && data.getData() != null) take(data.getData());
        else finish();
    }

    private void take(Uri file) {
        text.setText("Copying…");
        new Thread(() -> {
            String message;
            try {
                byte[] music = read(file);
                if (good(music)) {
                    store(music);
                    message = "Boss music added.\n\nYugi's, Kaiba's and Bakura's themes now play in their duels and against the bosses. "
                            + "You can switch them off in the game's menu under Game, Boss music.\n\nTap to close.";
                } else {
                    message = "This is not a boss music file, or it is damaged. Nothing was changed.\n\nTap to close.";
                }
            } catch (IOException | RuntimeException error) {
                message = "The file could not be read or copied. Nothing was changed.\n\nTap to close.";
            }
            String shown = message;
            runOnUiThread(() -> text.setText(shown));
        }).start();
    }

    private byte[] read(Uri file) throws IOException {
        try (InputStream in = getContentResolver().openInputStream(file)) {
            if (in == null) throw new IOException("no stream");
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] part = new byte[65536];
            for (int n; (n = in.read(part)) > 0; ) {
                out.write(part, 0, n);
                if (out.size() > MOST) return new byte[0];
            }
            return out.toByteArray();
        }
    }

    static boolean good(byte[] music) {
        if (music.length <= 40) return false;
        ByteBuffer head = ByteBuffer.wrap(music).order(ByteOrder.LITTLE_ENDIAN);
        if (head.getInt() != 0x4D544357 || head.getInt() != 1 || head.getInt() != 3) return false;
        CRC32 crc = new CRC32();
        crc.update(music, 16, music.length - 16);
        return (int) crc.getValue() == head.getInt();
    }

    private void store(byte[] music) throws IOException {
        File folder = new File(getFilesDir(), "music"), target = new File(folder, "boss-music.wctmusic"), fresh = new File(folder, "new");
        if (!folder.isDirectory() && !folder.mkdirs()) throw new IOException("no folder");
        try (FileOutputStream out = new FileOutputStream(fresh)) {
            out.write(music);
            out.getFD().sync();
        }
        if (!fresh.renameTo(target)) throw new IOException("not renamed");
    }
}
