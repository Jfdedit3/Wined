package com.winlator.cmod.wined;

import android.app.*;
import android.content.*;
import android.os.*;
import android.view.*;
import android.widget.*;
import androidx.preference.PreferenceManager;
import androidx.core.content.FileProvider;
import com.winlator.cmod.core.ProcessHelper;
import com.winlator.cmod.core.GPUInformation;
import com.winlator.cmod.container.*;
import java.io.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.zip.*;

public final class WinedToolsActivity extends Activity {
    private final ExecutorService worker=Executors.newSingleThreadExecutor();
    private LinearLayout body; private TextView status, controllerStatus;
    private SharedPreferences prefs;
    private boolean busy;
    private void label(String s) { TextView t=new TextView(this); t.setText(s); t.setTextSize(17); t.setPadding(0,12,0,8); body.addView(t); }
    private void button(String s,Runnable action) { Button b=new Button(this); b.setText(s); b.setOnClickListener(v->action.run()); body.addView(b); }
    private void toggle(String s,String key) { Switch sw=new Switch(this); sw.setText(s); sw.setChecked(prefs.getBoolean(key,false)); sw.setOnCheckedChangeListener((b,v)->prefs.edit().putBoolean(key,v).apply()); body.addView(sw); }
    @Override public void onCreate(Bundle state) {
        super.onCreate(state); setTitle("Wined — outils");
        prefs=PreferenceManager.getDefaultSharedPreferences(this);
        ScrollView scroll=new ScrollView(this); body=new LinearLayout(this); body.setOrientation(LinearLayout.VERTICAL); int pad=(int)(16*getResources().getDisplayMetrics().density); body.setPadding(pad,pad,pad,pad); scroll.addView(body); setContentView(scroll);
        label("Session et performances");
        toggle("Continuer les conteneurs en arrière-plan (expérimental)","winedBackground");
        toggle("Enregistrer les journaux Wine / DXVK","enable_wine_lifecycle_logs");
        label("Profil global (les profils par jeu ont priorité)");
        String[] names={"Manuel","Équilibré","Performance","Économie"}; String[] ids={"manual","balanced","performance","economy"};
        Spinner spinner=new Spinner(this); spinner.setAdapter(new ArrayAdapter<>(this,android.R.layout.simple_spinner_dropdown_item,names));
        spinner.setSelection(Math.max(0,Arrays.asList(ids).indexOf(prefs.getString("winedProfile","manual")))); body.addView(spinner);
        spinner.setOnItemSelectedListener(new android.widget.AdapterView.OnItemSelectedListener() {
            public void onItemSelected(AdapterView<?> p,View v,int pos,long id) { prefs.edit().putString("winedProfile",ids[pos]).apply(); }
            public void onNothingSelected(AdapterView<?> p) {}
        });
        button("Détection du téléphone / GPU",()->submit(()->{
            ActivityManager.MemoryInfo mem=new ActivityManager.MemoryInfo(); getSystemService(ActivityManager.class).getMemoryInfo(mem);
            report(Build.MODEL+" · "+GPUInformation.getRendererName()+" · "+(mem.totalMem/1048576)+" Mio RAM\nProfil suggéré : Équilibré. Le pilote graphique et le runtime installés restent inchangés.");
        }));
        label("Manettes connectées");
        com.winlator.cmod.inputcontrols.ControllerManager cm=com.winlator.cmod.inputcontrols.ControllerManager.getInstance();
        cm.init(getApplicationContext());
        Switch auto=new Switch(this);auto.setText("Attribution automatique des manettes");auto.setChecked(cm.isAutoGrabEnabled());auto.setOnCheckedChangeListener((v,on)->cm.setAutoGrabEnabled(on));body.addView(auto);
        Switch vibration=new Switch(this);vibration.setText("Vibrations");vibration.setChecked(cm.isMasterVibrationEnabled());vibration.setOnCheckedChangeListener((v,on)->cm.setMasterVibrationEnabled(on));body.addView(vibration);
        controllerStatus=new TextView(this); body.addView(controllerStatus); button("Actualiser / tester les boutons",this::controllers); controllers();
        label("Maintenance"); button("Vérifier les mises à jour",()->submit(()->{
            WinedUpdater.Release release=WinedUpdater.find(this);
            if(release==null) { report("Aucune version signée plus récente trouvée."); return; }
            runOnUiThread(()->{if(isFinishing()||isDestroyed())return;new AlertDialog.Builder(this).setTitle("Mise à jour "+release.tag).setMessage("Télécharger "+(release.size/1000000)+" Mo ? La signature et le SHA256 seront vérifiés avant installation.").setNegativeButton("Annuler",null).setPositiveButton("Télécharger",(d,w)->submit(()->{
                File apk=WinedUpdater.download(this,release,this::report);
                runOnUiThread(()->{if(isFinishing()||isDestroyed())return; try {startActivity(WinedUpdater.install(this,apk));} catch(Exception e){report("Installation : "+e.getMessage());}});
            })).show();});
        }));
        button("Exporter les diagnostics ZIP",()->submit(this::diagnostics));
        status=new TextView(this); body.addView(status);
    }
    @Override protected void onResume(){super.onResume();if(controllerStatus!=null)controllers();}
    private void controllers() {
        StringBuilder s=new StringBuilder();
        for(int id:InputDevice.getDeviceIds()) { InputDevice d=InputDevice.getDevice(id); if(d!=null&&((d.getSources()&InputDevice.SOURCE_GAMEPAD)==InputDevice.SOURCE_GAMEPAD||(d.getSources()&InputDevice.SOURCE_JOYSTICK)==InputDevice.SOURCE_JOYSTICK)) s.append(d.getName()).append(" (").append(id).append(")\n"); }
        controllerStatus.setText(s.length()==0?"Aucune manette détectée":s.toString()+"Appuie sur un bouton ou déplace un stick.");
    }
    @Override public boolean dispatchKeyEvent(KeyEvent e) {
        if((e.getSource()&InputDevice.SOURCE_GAMEPAD)==InputDevice.SOURCE_GAMEPAD&&controllerStatus!=null) {
            controllerStatus.setText("Bouton : "+KeyEvent.keyCodeToString(e.getKeyCode())+" · "+(e.getAction()==KeyEvent.ACTION_DOWN?"pressé":"relâché"));
            return true;
        }
        return super.dispatchKeyEvent(e);
    }
    @Override public boolean onGenericMotionEvent(MotionEvent e) {
        if((e.getSource()&InputDevice.SOURCE_JOYSTICK)==InputDevice.SOURCE_JOYSTICK&&controllerStatus!=null) {
            controllerStatus.setText(String.format(Locale.ROOT,"X %.2f · Y %.2f · Z %.2f · RZ %.2f",e.getAxisValue(0),e.getAxisValue(1),e.getAxisValue(11),e.getAxisValue(14))); return true;
        } return super.onGenericMotionEvent(e);
    }
    private interface Job { void run() throws Exception; }
    private void submit(Job job) {
        if(busy) { report("Une opération est déjà en cours."); return; }
        busy=true; worker.execute(()->{try{job.run();}catch(Exception e){report("Erreur : "+e.getMessage());}finally{runOnUiThread(()->busy=false);}});
    }
    private void report(String s) { runOnUiThread(()->{if(!isFinishing()&&!isDestroyed()&&status!=null)status.setText(s);}); }
    private void diagnostics() throws Exception {
        File zip=new File(getCacheDir(),"wined-diagnostics-"+System.currentTimeMillis()+".zip");
        try(ZipOutputStream out=new ZipOutputStream(new FileOutputStream(zip))) {
            out.putNextEntry(new ZipEntry("device.txt"));
            out.write((Build.MODEL+"\nAndroid "+Build.VERSION.RELEASE+"\n"+GPUInformation.getRendererName()+"\n").getBytes("UTF-8"));out.closeEntry();
            out.putNextEntry(new ZipEntry("recent-process-output.txt"));
            for(String line:ProcessHelper.getRecentDebugLines()) out.write((line+"\n").getBytes("UTF-8"));
            out.closeEntry();
            File root=new File(Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS),"WinXclipse/logs");
            collect(out,root,"logs",new long[]{16*1024*1024},0);
        }
        runOnUiThread(()->{if(isFinishing()||isDestroyed())return;new AlertDialog.Builder(this).setTitle("Diagnostics prêts").setMessage("Les logs peuvent contenir des chemins, noms de jeux ou informations privées. Vérifie le ZIP avant de le partager.").setNegativeButton("Fermer",null).setPositiveButton("Partager",(d,w)->{
            Intent i=new Intent(Intent.ACTION_SEND);i.setType("application/zip");i.putExtra(Intent.EXTRA_STREAM,FileProvider.getUriForFile(this,getPackageName()+".fileprovider",zip));i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);startActivity(Intent.createChooser(i,"Diagnostics Wined"));
        }).show();});
    }
    private void collect(ZipOutputStream out,File dir,String prefix,long[] remaining,int depth)throws IOException {
        if(depth>4||remaining[0]<=0||java.nio.file.Files.isSymbolicLink(dir.toPath()))return;
        File[] files=dir.listFiles();if(files==null)return;Arrays.sort(files,Comparator.comparingLong(File::lastModified).reversed());
        for(File f:files){if(remaining[0]<=0)break;if(java.nio.file.Files.isSymbolicLink(f.toPath()))continue;String name=prefix+"/"+f.getName();if(f.isDirectory()){collect(out,f,name,remaining,depth+1);continue;}
            if(!f.isFile()||!f.getName().matches("(?i).+\\.(log|txt)")||f.length()>remaining[0])continue;
            out.putNextEntry(new ZipEntry(name));try(InputStream in=new FileInputStream(f)){byte[] b=new byte[8192];int n;while(remaining[0]>0&&(n=in.read(b,0,(int)Math.min(b.length,remaining[0])))!=-1){out.write(b,0,n);remaining[0]-=n;}}out.closeEntry();}
    }
    @Override protected void onDestroy(){worker.shutdownNow();super.onDestroy();}
}
