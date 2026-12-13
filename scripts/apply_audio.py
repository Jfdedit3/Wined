# SPDX-License-Identifier: GPL-3.0-only
"""Wined automatic audio selection, applied to the pinned engine."""
from pathlib import Path

PATCHES = [
  [
    "java/com/winlator/cmod/container/Container.java",
    "DEFAULT_AUDIO_DRIVER = \"pulseaudio\"",
    "DEFAULT_AUDIO_DRIVER = \"auto\""
  ],
  [
    "java/com/winlator/cmod/container/Container.java",
    "private String midiSoundFont = \"\";",
    "private String midiSoundFont = \"wt_210k_G.sf2\";"
  ],
  [
    "res/values/arrays.xml",
    "<string-array name=\"audio_driver_entries\">\n",
    "<string-array name=\"audio_driver_entries\">\n        <item>Auto</item>\n"
  ],
  [
    "java/com/winlator/cmod/ContainerDetailFragment.java",
    "isEditMode() ? container.getMIDISoundFont() : \"\"",
    "isEditMode() ? container.getMIDISoundFont() : MidiManager.DEFAULT_SF2_FILE"
  ],
  [
    "java/com/winlator/cmod/XServerDisplayActivity.java",
    "private String audioDriver = Container.DEFAULT_AUDIO_DRIVER;",
    "private String audioDriver = Container.DEFAULT_AUDIO_DRIVER;\n    private boolean automaticAudio;"
  ],
  [
    "java/com/winlator/cmod/XServerDisplayActivity.java",
    "        // vkBasalt via Video tab (Container + Shortcut) - moved from shortcut-only",
    "        // Resolve Auto only after applying shortcut overrides; never save it as a manual choice.\n        automaticAudio = \"auto\".equals(audioDriver);\n        if (automaticAudio) {\n            audioDriver = \"pulseaudio\";\n            if (midiSoundFont == null || midiSoundFont.isEmpty())\n                midiSoundFont = MidiManager.DEFAULT_SF2_FILE;\n        }\n        // vkBasalt via Video tab (Container + Shortcut) - moved from shortcut-only"
  ],
  [
    "java/com/winlator/cmod/XServerDisplayActivity.java",
    "        environment.startEnvironmentComponents();",
    "        environment.startEnvironmentComponents(component -> {\n            if (!automaticAudio || !(component instanceof PulseAudioComponent)) {\n                component.start();\n                return;\n            }\n            PulseAudioComponent pulse = (PulseAudioComponent) component;\n            boolean ready = false;\n            try {\n                pulse.start();\n                ready = pulse.awaitStartupSink();\n            } catch (RuntimeException | LinkageError failure) {\n                Log.w(\"WinedAudio\", \"PulseAudio startup failed\", failure);\n            }\n            if (sessionStopped.get()) {\n                pulse.stop();\n                return;\n            }\n            if (ready) {\n                Log.i(\"WinedAudio\", \"Auto selected PulseAudio (AAudioSink available)\");\n                return;\n            }\n            Log.w(\"WinedAudio\", \"PulseAudio sink unavailable; falling back to ALSA-Reflector\");\n            pulse.stop();\n            audioDriver = \"alsa-reflector\";\n            envVars.remove(\"PULSE_SERVER\");\n            envVars.put(\"ANDROID_ALSA_SERVER\", rootPath + UnixSocketConfig.ALSA_SERVER_PATH);\n            envVars.put(\"ANDROID_ASERVER_USE_SHM\", \"true\");\n            ALSAServerComponent fallback = new ALSAServerComponent(\n                    UnixSocketConfig.createSocket(rootPath, UnixSocketConfig.ALSA_SERVER_PATH), true);\n            changeWineAudioDriver();\n            if (environment.replaceComponent(pulse, fallback)) {\n                fallback.start();\n                if (sessionStopped.get()) fallback.stop();\n            }\n        });"
  ],
  [
    "java/com/winlator/cmod/XServerDisplayActivity.java",
    "if (!audioDriver.equals(container.getExtra(\"audioDriver\"))) {",
    "if (automaticAudio || !audioDriver.equals(container.getExtra(\"audioDriver\"))) {"
  ],
  [
    "java/com/winlator/cmod/XServerDisplayActivity.java",
    "File rootDir = imageFs.getRootDir();\n            File userRegFile = new File(rootDir, ImageFs.WINEPREFIX+\"/user.reg\");",
    "File userRegFile = new File(new File(container.getRootDir(), \".wine\"), \"user.reg\");"
  ],
  [
    "java/com/winlator/cmod/xenvironment/XEnvironment.java",
    "    public void startEnvironmentComponents() {\n        FileUtils.clear(getTmpDir());\n        for (EnvironmentComponent environmentComponent : this) {\n            if (stopped) break;\n            environmentComponent.start();\n        }\n    }",
    "    public void startEnvironmentComponents() {\n        startEnvironmentComponents(EnvironmentComponent::start);\n    }\n\n    public void startEnvironmentComponents(java.util.function.Consumer<EnvironmentComponent> starter) {\n        FileUtils.clear(getTmpDir());\n        for (EnvironmentComponent environmentComponent : this) {\n            if (stopped) break;\n            starter.accept(environmentComponent);\n        }\n    }\n\n    // Replace in place so the current startup iterator and lifecycle lookups stay valid.\n    public boolean replaceComponent(EnvironmentComponent oldComponent, EnvironmentComponent replacement) {\n        int index = components.indexOf(oldComponent);\n        if (stopped || index < 0) return false;\n        replacement.environment = this;\n        components.set(index, replacement);\n        return !stopped;\n    }"
  ],
  [
    "java/com/winlator/cmod/xenvironment/components/PulseAudioComponent.java",
    "    private static native boolean nativeReloadAaudioSink(String serverPath, int volumePercent);",
    "    /** Wait for the real AAudio sink, not just a socket file. Called off the UI thread. */\n    public boolean awaitStartupSink() {\n        long deadline = android.os.SystemClock.elapsedRealtime() + 4000L;\n        while (android.os.SystemClock.elapsedRealtime() < deadline) {\n            if (socketConfig == null || socketConfig.path == null) return false;\n            synchronized (lock) {\n                if (pid <= 0) return false;\n            }\n            if (new File(socketConfig.path).exists() && nativeHasStartupSink(socketConfig.path)) return true;\n            android.os.SystemClock.sleep(120L);\n        }\n        return false;\n    }\n\n    private static native boolean nativeHasStartupSink(String serverPath);\n    private static native boolean nativeReloadAaudioSink(String serverPath, int volumePercent);"
  ]
]

NATIVE_PROBE = "\n/* Read-only startup probe; never reload a healthy sink or move active clients. */\ntypedef struct pa_sink_info pa_sink_info;\ntypedef void (*startup_sink_cb)(pa_context *, const pa_sink_info *, int, void *);\n\nstatic void startup_sink_callback(pa_context *context, const pa_sink_info *info,\n                                  int eol, void *userdata) {\n    (void) context;\n    if (eol == 0 && info) *(int *)userdata = 1;\n}\n\nJNIEXPORT jboolean JNICALL\nJava_com_winlator_cmod_xenvironment_components_PulseAudioComponent_nativeHasStartupSink(\n        JNIEnv *env, jclass clazz, jstring server_path) {\n    (void) clazz;\n    if (!server_path) return JNI_FALSE;\n    const char *path = (*env)->GetStringUTFChars(env, server_path, NULL);\n    if (!path) return JNI_FALSE;\n    int found = 0, success = 0;\n    void *handle = dlopen(\"libpulse.so\", RTLD_NOW | RTLD_LOCAL);\n    if (handle) {\n        pulse_api api;\n        if (load_pulse_api(handle, &api)) {\n            pa_operation *(*get_sink)(pa_context *, const char *, startup_sink_cb, void *) = NULL;\n            *(void **)(&get_sink) = dlsym(handle, \"pa_context_get_sink_info_by_name\");\n            if (get_sink) {\n                pa_mainloop *loop = api.mainloop_new();\n                pa_context *context = loop\n                        ? api.context_new(api.mainloop_get_api(loop), \"Wined startup audio probe\") : NULL;\n                if (context && api.context_connect(context, path, PA_CONTEXT_NOAUTOSPAWN, NULL) >= 0\n                        && iterate_until_context_ready(&api, loop, context)) {\n                    success = wait_for_operation(&api, loop, context,\n                            get_sink(context, \"AAudioSink\", startup_sink_callback, &found));\n                }\n                if (context) {\n                    api.context_disconnect(context);\n                    api.context_unref(context);\n                }\n                if (loop) api.mainloop_free(loop);\n            }\n        }\n        dlclose(handle);\n    }\n    (*env)->ReleaseStringUTFChars(env, server_path, path);\n    return success && found ? JNI_TRUE : JNI_FALSE;\n}\n"

def apply_audio(main: Path):
    for relative, old, new in PATCHES:
        path = main / relative
        source = path.read_text(encoding="utf-8")
        if source.count(old) != 1:
            raise RuntimeError(f"Audio overlay: unexpected upstream anchor in {relative}: {old[:80]}")
        path.write_text(source.replace(old, new, 1), encoding="utf-8")
    bridge = main / "cpp/winlator/pulseaudio_reload_bridge.c"
    source = bridge.read_text(encoding="utf-8")
    if "static int wait_for_operation" not in source or "nativeHasStartupSink" in source:
        raise RuntimeError("Audio overlay: unexpected native PulseAudio bridge")
    bridge.write_text(source + NATIVE_PROBE, encoding="utf-8")
    print("Wined Auto audio overlay applied.")
