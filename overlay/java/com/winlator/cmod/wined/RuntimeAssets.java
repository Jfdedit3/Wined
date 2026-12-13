package com.winlator.cmod.wined;
import android.content.Context;
import com.winlator.cmod.contents.ResumableDownload;
import java.io.*;
import java.security.MessageDigest;
import java.util.*;

public final class RuntimeAssets {
    private static final String[] NAMES={"imagefs.tzst","proton-9.0-arm64ec.tzst"};
    private RuntimeAssets(){}
    private static Properties manifest(Context c)throws IOException{
        Properties p=new Properties();
        try(InputStream in=c.getAssets().open("wined-runtime.properties")){p.load(in);}
        catch(FileNotFoundException e){return p;}
        return p;
    }
    private static boolean managed(String name){return Arrays.asList(NAMES).contains(name);}
    private static String hash(File f)throws IOException{
        try{
            MessageDigest d=MessageDigest.getInstance("SHA-256");
            try(InputStream in=new FileInputStream(f)){byte[] b=new byte[131072];int n;while((n=in.read(b))!=-1)d.update(b,0,n);}
            StringBuilder s=new StringBuilder();for(byte x:d.digest())s.append(String.format(Locale.ROOT,"%02x",x&255));return s.toString();
        }catch(java.security.NoSuchAlgorithmException e){throw new IOException(e);}
    }
    private static synchronized File ensure(Context c,String name,Properties p)throws IOException{
        String tag=p.getProperty("release",""), expected=p.getProperty(name+".sha256","");
        if(!managed(name)||!tag.matches("v0\\.1\\.0-preview\\.[0-9]+\\.[0-9]+")||!expected.matches("[a-f0-9]{64}"))throw new IOException("Invalid runtime manifest");
        long size;
        try{size=Long.parseLong(p.getProperty(name+".size","0"));}catch(NumberFormatException e){throw new IOException(e);}
        if(size<=0||size>2_000_000_000L)throw new IOException("Invalid runtime size");
        File dir=new File(c.getFilesDir(),"wined-runtime-cache");
        if(!dir.isDirectory()&&!dir.mkdirs())throw new IOException("Runtime cache unavailable");
        File dst=new File(dir,expected+".tzst"), pending=new File(dir,expected+".pending");
        if(dst.isFile()&&dst.length()==size&&expected.equals(hash(dst)))return dst;
        dst.delete();
        if(ResumableDownload.download("https://github.com/Jfdedit3/Wined/releases/download/"+tag+"/runtime-"+name,pending,new ResumableDownload.Control(),null)!=ResumableDownload.Result.COMPLETE)
            throw new IOException("Runtime download failed");
        if(pending.length()!=size||!expected.equals(hash(pending))){ResumableDownload.discard(pending);throw new IOException("Runtime SHA256 mismatch");}
        if(!pending.renameTo(dst))throw new IOException("Runtime cache commit failed");
        ResumableDownload.discard(pending);
        return dst;
    }
    public static void prefetchIfNeeded(Context c,boolean imageNeeded,boolean wineNeeded)throws IOException{
        Properties p=manifest(c);if(p.isEmpty())return;
        if(imageNeeded)ensure(c,NAMES[0],p);
        if(wineNeeded)ensure(c,NAMES[1],p);
    }
    public static InputStream open(Context c,String name)throws IOException{
        try{return c.getAssets().open(name);}
        catch(FileNotFoundException e){
            if(!managed(name))throw e;
            Properties p=manifest(c);if(p.isEmpty())throw e;
            return new BufferedInputStream(new FileInputStream(ensure(c,name,p)));
        }
    }
}
