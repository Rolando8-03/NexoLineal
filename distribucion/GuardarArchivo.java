package ni.edu.nexolineal;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.util.Base64;
import androidx.activity.result.ActivityResult;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.ActivityCallback;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.io.IOException;
import java.io.OutputStream;

@CapacitorPlugin(name = "GuardarArchivo")
public class GuardarArchivo extends Plugin {
    @PluginMethod
    public void guardar(PluginCall call) {
        String tipo = call.getString("tipo", "");
        String nombre = call.getString("nombre", "NexoLineal");
        if (!tipo.equals("application/pdf") && !tipo.equals("text/csv")) {
            call.reject("Tipo de archivo no admitido.");
            return;
        }
        Intent intent = new Intent(Intent.ACTION_CREATE_DOCUMENT);
        intent.setType(tipo);
        intent.addCategory(Intent.CATEGORY_OPENABLE);
        intent.putExtra(Intent.EXTRA_TITLE, nombre);
        startActivityForResult(call, intent, "guardado");
    }

    @ActivityCallback
    private void guardado(PluginCall call, ActivityResult result) {
        if (call == null) return;
        Intent datos = result.getData();
        if (result.getResultCode() != Activity.RESULT_OK || datos == null || datos.getData() == null) {
            call.resolve();
            return;
        }
        Uri destino = datos.getData();
        try (OutputStream flujo = getContext().getContentResolver().openOutputStream(destino, "w")) {
            if (flujo == null) throw new IOException("El destino no está disponible.");
            flujo.write(Base64.decode(call.getString("contenido", ""), Base64.DEFAULT));
            call.resolve();
        } catch (IOException | IllegalArgumentException e) {
            call.reject("No se pudo guardar el archivo.", e);
        }
    }
}
