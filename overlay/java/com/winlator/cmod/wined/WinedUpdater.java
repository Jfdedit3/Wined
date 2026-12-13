package com.winlator.cmod.wined;

import android.content.*;
import android.content.pm.*;
import android.os.Build;
import androidx.core.content.FileProvider;
import org.json.*;
import java.io.*;
import java.net.*;
import java.security.MessageDigest;
import java.util.*;

final class WinedUpdater {
    private static final String API = "https://api.github.com/repos/Jfdedit3/Wined/releases?per_page=30";
    private static final String PREFIX = "https://github.com/Jfdedit3/Wined/releases/download/";
    private static final String APK = "Wined-0.1.0-arm64.apk";
    interface Progress { void report(String text); }
    static final class Release {
        String tag, apkUrl, sumsUrl;
        long code, size;
    }
    private static HttpURLConnection connect(String address, long offset) throws Exception {
        URL u = new URL(address);
        if (!"https".equals(u.getProtocol())) throw new IOException("HTTPS requis");
        HttpURLConnection c = (HttpURLConnection) u.openConnection();
        c.setConnectTimeout(15000); c.setReadTimeout(30000);
        c.setRequestProperty("User-Agent", "Wined-Android");
        c.setRequestProperty("Accept-Encoding", "identity");
        if (offset > 0) c.setRequestProperty("Range", "bytes="+offset+"-");
        c.setInstanceFollowRedirects(true);
        return c;
    }
    private static String text(String address, int limit) throws Exception {
        HttpURLConnection c = connect(address, 0);
        try {
            if (c.getResponseCode()!=200 || !"https".equals(c.getURL().getProtocol())) throw new IOException("HTTP "+c.getResponseCode());
            try (InputStream in=c.getInputStream(); ByteArrayOutputStream out=new ByteArrayOutputStream()) {
                byte[] buf=new byte[8192]; int n;
                while((n=in.read(buf))!=-1) { if(out.size()+n>limit) throw new IOException("Réponse trop grande"); out.write(buf,0,n); }
                return out.toString("UTF-8");
            }
        } finally { c.disconnect(); }
    }
    static Release find(Context context) throws Exception {
        PackageInfo installed=context.getPackageManager().getPackageInfo(context.getPackageName(),0);
        long current=Build.VERSION.SDK_INT>=28?installed.getLongVersionCode():installed.versionCode;
        JSONArray list=new JSONArray(text(API, 4*1024*1024)); Release best=null;
        for(int i=0;i<list.length();i++) {
            JSONObject r=list.getJSONObject(i);
            if(r.optBoolean("draft")) continue;
            String tag=r.optString("tag_name"); long code=WinedPolicy.releaseCode(tag);
            if(code<=current || (best!=null&&code<=best.code)) continue;
            Release x=new Release(); x.tag=tag; x.code=code;
            JSONArray assets=r.getJSONArray("assets");
            for(int j=0;j<assets.length();j++) {
                JSONObject a=assets.getJSONObject(j); String name=a.optString("name");
                String url=a.optString("browser_download_url");
                if(!url.equals(PREFIX+tag+"/"+name)) continue;
                if(APK.equals(name)) { x.apkUrl=url; x.size=a.optLong("size"); }
                if("SHA256SUMS".equals(name)) x.sumsUrl=url;
            }
            if(x.apkUrl!=null&&x.sumsUrl!=null&&x.size>0&&x.size<=2_000_000_000L) best=x;
        }
        return best;
    }
    static File download(Context context, Release release, Progress progress) throws Exception {
        String expected=null;
        for(String line:text(release.sumsUrl,65536).split("\\r?\\n")) {
            String[] parts=line.trim().split("\\s+",2);
            if(parts.length==2&&parts[0].matches("(?i)[a-f0-9]{64}")&&APK.equals(parts[1].replaceFirst("^\\*",""))) expected=parts[0];
        }
        if(expected==null) throw new IOException("SHA256 de l'APK absent");
        File dir=new File(context.getFilesDir(),"wined-updates");
        if(!dir.isDirectory()&&!dir.mkdirs()) throw new IOException("Dossier inaccessible");
        File partial=new File(dir,release.tag+".part"), complete=new File(dir,release.tag+".apk");
        if(complete.isFile() && complete.length()==release.size && expected.equalsIgnoreCase(digest(complete))) {
            verifyPackage(context,complete,release.code); return complete;
        }
        if(partial.length()>release.size) partial.delete();
        long offset=partial.length();
        if(offset<release.size) {
            HttpURLConnection c=connect(release.apkUrl,offset);
            try {
                int status=c.getResponseCode();
                if(!"https".equals(c.getURL().getProtocol())) throw new IOException("Redirection non HTTPS");
                if(status==200) offset=0;
                else if(status!=206 || offset==0 || !("bytes "+offset+"-"+(release.size-1)+"/"+release.size).equals(c.getHeaderField("Content-Range")))
                    throw new IOException("Réponse de reprise incorrecte: "+status);
                try(InputStream in=c.getInputStream(); FileOutputStream out=new FileOutputStream(partial,offset>0)) {
                    byte[] buf=new byte[128*1024]; int n, last=-1; long total=offset;
                    while((n=in.read(buf))!=-1) {
                        if(Thread.currentThread().isInterrupted()) throw new InterruptedIOException();
                        total+=n; if(total>release.size) throw new IOException("Taille inattendue");
                        out.write(buf,0,n); int percent=(int)(total*100/release.size);
                        if(percent!=last) { last=percent; progress.report("Téléchargement : "+percent+" %"); }
                    }
                    out.getFD().sync();
                }
            } finally { c.disconnect(); }
        }
        if(partial.length()!=release.size) throw new IOException("Téléchargement incomplet — réessaie pour reprendre");
        progress.report("Vérification SHA256 et signature…");
        if(!expected.equalsIgnoreCase(digest(partial))) { partial.delete(); throw new IOException("SHA256 incorrect"); }
        if(!partial.renameTo(complete)) throw new IOException("Impossible de finaliser le fichier");
        try { verifyPackage(context,complete,release.code); }
        catch(Exception e) { complete.delete(); throw e; }
        return complete;
    }
    private static String digest(File file) throws Exception {
        MessageDigest sha=MessageDigest.getInstance("SHA-256");
        try(InputStream in=new FileInputStream(file)) { byte[] b=new byte[131072]; int n; while((n=in.read(b))!=-1) sha.update(b,0,n); }
        StringBuilder s=new StringBuilder(); for(byte x:sha.digest()) s.append(String.format(Locale.ROOT,"%02x",x&255)); return s.toString();
    }
    @SuppressWarnings("deprecation") private static void verifyPackage(Context c,File file,long expected) throws Exception {
        PackageManager pm=c.getPackageManager();
        int flags=Build.VERSION.SDK_INT>=28?PackageManager.GET_SIGNING_CERTIFICATES:PackageManager.GET_SIGNATURES;
        PackageInfo installed=pm.getPackageInfo(c.getPackageName(),flags), archive=pm.getPackageArchiveInfo(file.getPath(),flags);
        if(archive==null||!c.getPackageName().equals(archive.packageName)) throw new IOException("Package APK incorrect");
        long oldCode=Build.VERSION.SDK_INT>=28?installed.getLongVersionCode():installed.versionCode;
        long newCode=Build.VERSION.SDK_INT>=28?archive.getLongVersionCode():archive.versionCode;
        if(newCode!=expected||newCode<=oldCode) throw new IOException("Version APK incorrecte");
        Signature[] a=Build.VERSION.SDK_INT>=28?installed.signingInfo.getApkContentsSigners():installed.signatures;
        Signature[] b=Build.VERSION.SDK_INT>=28?archive.signingInfo.getApkContentsSigners():archive.signatures;
        if(a==null||b==null||a.length==0||!new HashSet<>(Arrays.asList(a)).equals(new HashSet<>(Arrays.asList(b)))) throw new IOException("Certificat APK différent");
    }
    static Intent install(Context c,File apk) {
        Intent i=new Intent(Intent.ACTION_VIEW);
        i.setDataAndType(FileProvider.getUriForFile(c,c.getPackageName()+".fileprovider",apk),"application/vnd.android.package-archive");
        i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
        return i;
    }
}
