package ni.edu.nexolineal;

import android.os.Bundle;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        registerPlugin(GuardarArchivo.class);
        super.onCreate(savedInstanceState);
    }
}
