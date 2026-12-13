package com.winlator.cmod.wined;
import java.io.*;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import org.json.*;

public final class BackupIntegrity {
    private static final String MANIFEST=".wined-backup-sha256.json";
    private BackupIntegrity(){}
    private static String sha(File f)throws Exception{
        MessageDigest d=MessageDigest.getInstance("SHA-256");
        try(InputStream in=new FileInputStream(f)){byte[] b=new byte[131072];int n;while((n=in.read(b))!=-1)d.update(b,0,n);}
        StringBuilder s=new StringBuilder();for(byte x:d.digest())s.append(String.format(Locale.ROOT,"%02x",x&255));return s.toString();
    }
    private static void collect(File root,File f,JSONObject result)throws Exception{
        if(Files.isSymbolicLink(f.toPath()))return;
        if(f.isDirectory()){File[] list=f.listFiles();if(list==null)throw new IOException("Backup unreadable");for(File x:list)collect(root,x,result);}
        else if(f.isFile()){
            String path=root.toPath().relativize(f.toPath()).toString();
            if(!MANIFEST.equals(path))result.put(path,sha(f));
        }
    }
    public static void write(File root)throws IOException{
        try{
            JSONObject hashes=new JSONObject();collect(root,root,hashes);
            File dest=new File(root,MANIFEST);
            try(FileOutputStream out=new FileOutputStream(dest)){out.write(hashes.toString().getBytes("UTF-8"));out.getFD().sync();}
        }catch(Exception e){throw new IOException("Backup checksum failed",e);}
    }
    public static void verifyIfPresent(File root)throws IOException{
        File manifest=new File(root,MANIFEST);
        if(!manifest.exists())return;
        try{
            if(Files.isSymbolicLink(manifest.toPath())||!manifest.isFile()||manifest.length()>32L*1024*1024)throw new IOException("Invalid backup manifest");
            JSONObject expected=new JSONObject(new String(Files.readAllBytes(manifest.toPath()),"UTF-8"));
            JSONObject actual=new JSONObject();collect(root,root,actual);
            if(expected.length()!=actual.length())throw new IOException("Backup file count mismatch");
            Iterator<String> keys=expected.keys();
            while(keys.hasNext()){String k=keys.next();if(!expected.getString(k).equals(actual.optString(k)))throw new IOException("Backup checksum mismatch: "+k);}
        }catch(Exception e){throw new IOException("Backup verification failed",e);}
    }
    public static void removeManifest(File root){new File(root,MANIFEST).delete();}
}
