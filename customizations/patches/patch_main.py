#!/usr/bin/env python3
"""
Patch para o processo principal do Feishin (out/main/index.js e out/preload/index.js).
Transforma o widget de bandeja padrão do macOS em um Mini Painel flutuante Liquid Glass.
"""

import sys
import os

def patch_main(main_js_path):
    if not os.path.exists(main_js_path):
        print(f"[!] Erro: Arquivo {main_js_path} não encontrado.")
        return False

    with open(main_js_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Target 1: createTray customization
    target = """  if (!isMacOS()) {
    tray.on("click", () => {
      if (store.get("window_minimize_to_tray") && mainWindow?.isVisible()) {
        hideMainWindowToTray();
      } else {
        showMainWindow();
      }
    });
  }
  tray.setToolTip("Feishin");
  tray.setContextMenu(contextMenu);"""

    helper_code = """
let trayMiniWindow = null;
let lastTrayState = null;

function createTrayMiniWindow() {
  if (trayMiniWindow && !trayMiniWindow.isDestroyed()) return trayMiniWindow;

  trayMiniWindow = new require$$0.BrowserWindow({
    width: 330,
    height: 470,
    show: false,
    frame: false,
    fullscreenable: false,
    resizable: false,
    transparent: true,
    backgroundColor: "#00000000",
    alwaysOnTop: true,
    skipTaskbar: true,
    hasShadow: true,
    vibrancy: "popover",
    visualEffectState: "active",
    webPreferences: {
      backgroundThrottling: true,
      sandbox: false,
      contextIsolation: false,
      nodeIntegration: true,
      webSecurity: false
    }
  });

  trayMiniWindow.loadFile(path$1.join(__dirname, "../renderer/tray-panel.html"));

  trayMiniWindow.on("blur", () => {
    if (trayMiniWindow && !trayMiniWindow.isDestroyed() && trayMiniWindow.isVisible()) {
      trayMiniWindow.hide();
      if (mainWindow && !mainWindow.isDestroyed()) {
        mainWindow.webContents.send("tray-panel-visibility", false);
      }
    }
  });

  trayMiniWindow.webContents.on("did-finish-load", () => {
    if (lastTrayState && trayMiniWindow && !trayMiniWindow.isDestroyed()) {
      trayMiniWindow.webContents.send("tray-panel-update-state", lastTrayState);
    }
  });

  return trayMiniWindow;
}

function toggleTrayMiniPanel(bounds) {
  const win = createTrayMiniWindow();
  if (win.isVisible()) {
    win.hide();
    if (mainWindow && !mainWindow.isDestroyed()) {
      mainWindow.webContents.send("tray-panel-visibility", false);
    }
    return;
  }
  const tb = bounds || tray.getBounds();
  const wb = win.getBounds();
  const display = require$$0.screen.getDisplayMatching(tb);
  let x = Math.round(tb.x + (tb.width / 2) - (wb.width / 2));
  let y = Math.round(tb.y + tb.height + 4);
  x = Math.max(display.workArea.x + 8, Math.min(x, display.workArea.x + display.workArea.width - wb.width - 8));
  win.setPosition(x, y, false);
  win.show();
  win.focus();

  if (mainWindow && !mainWindow.isDestroyed()) {
    mainWindow.webContents.send("tray-panel-visibility", true);
  }
  if (lastTrayState) {
    win.webContents.send("tray-panel-update-state", lastTrayState);
  }
  if (mainWindow && !mainWindow.isDestroyed()) {
    mainWindow.webContents.send("tray-panel-request-state");
  }
}

function initPersonalOsTray(tray, contextMenu) {
  tray.on("click", (_event, bounds) => {
    toggleTrayMiniPanel(bounds);
  });

  tray.on("right-click", () => {
    tray.popUpContextMenu(contextMenu);
  });
}

if (!require$$0.ipcMain.eventNames().includes("tray-panel-send-state")) {
  require$$0.ipcMain.on("tray-panel-send-state", (_event, state) => {
    lastTrayState = state;
    if (trayMiniWindow && !trayMiniWindow.isDestroyed()) {
      trayMiniWindow.webContents.send("tray-panel-update-state", state);
    }
  });
}

if (!require$$0.ipcMain.eventNames().includes("tray-panel-action")) {
  require$$0.ipcMain.on("tray-panel-action", (_event, action, payload) => {
    if (action === "open-main-window") {
      if (mainWindow === null) createWindow(false);
      else showMainWindow();
      if (trayMiniWindow && !trayMiniWindow.isDestroyed()) trayMiniWindow.hide();
      return;
    }
    if (action === "request-sync") {
      if (lastTrayState && trayMiniWindow && !trayMiniWindow.isDestroyed()) {
        trayMiniWindow.webContents.send("tray-panel-update-state", lastTrayState);
      }
      if (mainWindow && !mainWindow.isDestroyed()) {
        mainWindow.webContents.send("tray-panel-request-state");
      }
      return;
    }
    if (mainWindow && !mainWindow.isDestroyed()) {
      mainWindow.webContents.send("tray-panel-execute-action", { action, payload });
    }
  });
}

if (!require$$0.ipcMain.eventNames().includes("request-open-settings")) {
  require$$0.ipcMain.on("request-open-settings", () => {
    if (mainWindow && !mainWindow.isDestroyed()) {
      mainWindow.webContents.send("renderer-open-settings");
    }
  });
}

if (!require$$0.ipcMain.eventNames().includes("window-set-fullscreen")) {
  require$$0.ipcMain.on("window-set-fullscreen", (_event, flag) => {
    if (mainWindow && !mainWindow.isDestroyed()) {
      mainWindow.setFullScreen(flag !== undefined ? !!flag : !mainWindow.isFullScreen());
      store.set("fullscreen", mainWindow.isFullScreen());
    }
  });
}

if (!require$$0.ipcMain.eventNames().includes("window-toggle-fullscreen")) {
  require$$0.ipcMain.on("window-toggle-fullscreen", () => {
    if (mainWindow && !mainWindow.isDestroyed()) {
      const next = !mainWindow.isFullScreen();
      mainWindow.setFullScreen(next);
      store.set("fullscreen", next);
    }
  });
}

if (!require$$0.ipcMain.eventNames().includes("window-is-fullscreen")) {
  require$$0.ipcMain.handle("window-is-fullscreen", () => {
    return mainWindow && !mainWindow.isDestroyed() ? mainWindow.isFullScreen() : false;
  });
}
"""

    replacement = helper_code + """
  tray.setToolTip("Feishin — Personal OS");
  if (isMacOS()) {
    initPersonalOsTray(tray, contextMenu);
  } else {
    tray.on("click", () => {
      if (store.get("window_minimize_to_tray") && mainWindow?.isVisible()) {
        hideMainWindowToTray();
      } else {
        showMainWindow();
      }
    });
    tray.setContextMenu(contextMenu);
  }"""

    target_watchdog = """  mainWindow.webContents.on("render-process-gone", (_event, details) => {
    log.error("Renderer process gone", {
      exitCode: details.exitCode,
      reason: details.reason
    });
  });
  mainWindow.webContents.on("unresponsive", () => {
    log.error("Renderer process unresponsive");
  });"""

    replacement_watchdog = """  let _recoveringRenderer = false;
  mainWindow.webContents.on("render-process-gone", (_event, details) => {
    log.error("Renderer process gone", {
      exitCode: details.exitCode,
      reason: details.reason
    });
    if (details.reason !== "clean-exit" && mainWindow && !mainWindow.isDestroyed()) {
      if (_recoveringRenderer) return;
      _recoveringRenderer = true;
      log.warn("Auto-recovering Feishin renderer process in 300ms...");
      setTimeout(() => {
        try {
          if (mainWindow && !mainWindow.isDestroyed()) {
            mainWindow.webContents.reload();
            log.info("Feishin renderer reloaded successfully after crash recovery");
          }
        } catch (err) {
          log.error("Failed to reload webContents, recreating window", err);
          try {
            mainWindow.destroy();
            createWindow(false);
          } catch (e2) {}
        } finally {
          setTimeout(() => { _recoveringRenderer = false; }, 3000);
        }
      }, 300);
    }
  });
  mainWindow.on("blur", () => {
    mainWindow?.webContents.send("window-focus-state", false);
  });
  mainWindow.on("focus", () => {
    mainWindow?.webContents.send("window-focus-state", true);
  });
  mainWindow.on("hide", () => {
    mainWindow?.webContents.send("window-visibility-state", false);
    if (global.gc) {
      try { global.gc(); } catch (e) {}
    }
  });
  mainWindow.on("show", () => {
    mainWindow?.webContents.send("window-visibility-state", true);
  });
  mainWindow.on("minimize", () => {
    mainWindow?.webContents.send("window-visibility-state", false);
    if (global.gc) {
      try { global.gc(); } catch (e) {}
    }
  });
  mainWindow.on("restore", () => {
    mainWindow?.webContents.send("window-visibility-state", true);
  });
  mainWindow.on("enter-full-screen", () => {
    store.set("fullscreen", true);
    mainWindow?.webContents.send("window-fullscreen-state", true);
  });
  mainWindow.on("leave-full-screen", () => {
    store.set("fullscreen", false);
    mainWindow?.webContents.send("window-fullscreen-state", false);
  });
  try {
    electronLocalShortcut.register(mainWindow, "CommandOrControl+Control+F", () => {
      if (mainWindow && !mainWindow.isDestroyed()) {
        const next = !mainWindow.isFullScreen();
        mainWindow.setFullScreen(next);
        store.set("fullscreen", next);
      }
    });
    electronLocalShortcut.register(mainWindow, "F11", () => {
      if (mainWindow && !mainWindow.isDestroyed()) {
        const next = !mainWindow.isFullScreen();
        mainWindow.setFullScreen(next);
        store.set("fullscreen", next);
      }
    });
  } catch (e) {}
  mainWindow.webContents.on("unresponsive", () => {
    log.error("Renderer process unresponsive");
    setTimeout(() => {
      try {
        if (mainWindow && !mainWindow.isDestroyed() && mainWindow.webContents.isCrashed()) {
          mainWindow.webContents.reload();
        }
      } catch (e) {}
    }, 4000);
  });
  require$$0.app.on("child-process-gone", (_event, details) => {
    log.error("Child process gone", details);
  });
  try {
    require$$0.powerMonitor?.on("lock-screen", () => {
      mainWindow?.webContents.send("window-visibility-state", false);
    });
    require$$0.powerMonitor?.on("suspend", () => {
      mainWindow?.webContents.send("window-visibility-state", false);
    });
    require$$0.powerMonitor?.on("unlock-screen", () => {
      if (mainWindow && !mainWindow.isDestroyed() && mainWindow.isVisible()) {
        mainWindow.webContents.send("window-visibility-state", true);
      }
    });
    require$$0.powerMonitor?.on("resume", () => {
      if (mainWindow && !mainWindow.isDestroyed() && mainWindow.isVisible()) {
        mainWindow.webContents.send("window-visibility-state", true);
      }
    });
  } catch (e) {}"""

    target_flags = 'require$$0.app.commandLine.appendSwitch("js-flags", "--expose-gc");'
    replacement_flags = """require$$0.app.commandLine.appendSwitch("js-flags", "--expose-gc --max-semi-space-size=16");
if (process.platform === "darwin") {
  require$$0.app.commandLine.appendSwitch("host-resolver-rules", "MAP instance-20260907-0637.tail798a9b.ts.net 100.99.207.96");
  require$$0.app.commandLine.appendSwitch("enable-features", "Metal,CanvasOopRasterization,Accelerated2dCanvas");
  require$$0.app.commandLine.appendSwitch("disable-background-networking");
  require$$0.app.commandLine.appendSwitch("disable-component-update");
  require$$0.app.commandLine.appendSwitch("disable-domain-reliability");
  require$$0.app.commandLine.appendSwitch("disable-sync");
  require$$0.app.commandLine.appendSwitch("disable-breakpad");
  require$$0.app.commandLine.appendSwitch("disable-spell-checking");
  require$$0.app.commandLine.appendSwitch("disable-print-preview");
  require$$0.app.commandLine.appendSwitch("disable-speech-api");
  require$$0.app.commandLine.appendSwitch("renderer-process-limit", "3");
}"""

    if target in content:
        content = content.replace(target, replacement, 1)
        print("[✓] Patch aplicado em out/main/index.js com sucesso (Tray Mini Panel).")
    elif "initPersonalOsTray" in content:
        print("[-] Patch Tray Mini Panel já presente em out/main/index.js.")
    else:
        print("[!] Aviso: Target Tray não encontrado em out/main/index.js.")

    if target_watchdog in content:
        content = content.replace(target_watchdog, replacement_watchdog, 1)
        print("[✓] Patch Watchdog Auto-Recovery e Ciclo de Vida aplicado em out/main/index.js com sucesso.")
    elif "_recoveringRenderer" in content:
        print("[-] Patch Watchdog Auto-Recovery já presente em out/main/index.js.")
    else:
        print("[!] Aviso: Target Watchdog não encontrado em out/main/index.js.")

    if target_flags in content:
        content = content.replace(target_flags, replacement_flags, 1)
        print("[✓] Patch Performance macOS e V8 Flags aplicado em out/main/index.js com sucesso.")
    elif "Metal,CanvasOopRasterization" in content:
        print("[-] Patch Performance macOS já presente em out/main/index.js.")
    else:
        print("[!] Aviso: Target Flags não encontrado em out/main/index.js.")

    # Patch Real Full Screen BrowserWindow Options
    target_win_opts = 'mainWindow = new require$$0.BrowserWindow({\n    autoHideMenuBar: true,\n    frame: false,'
    replacement_win_opts = 'mainWindow = new require$$0.BrowserWindow({\n    autoHideMenuBar: true,\n    frame: false,\n    fullscreenable: true,\n    simpleFullscreen: false,'
    if target_win_opts in content:
        content = content.replace(target_win_opts, replacement_win_opts, 1)
        print("[✓] Patch BrowserWindow fullscreenable & simpleFullscreen aplicado.")
    elif "fullscreenable: true" in content:
        print("[-] Patch BrowserWindow fullscreenable já presente.")

    # Patch Real Full Screen Startup macOS
    target_show = """      const maximized = store.get("maximized");
      const fullScreen = store.get("fullscreen");
      if (maximized) {
        mainWindow.maximize();
      }
      if (fullScreen) {
        mainWindow.setFullScreen(true);
      }"""

    replacement_show = """      const maximized = store.get("maximized");
      const fullScreen = store.get("fullscreen", process.platform === "darwin");
      if (fullScreen !== false && (process.platform === "darwin" || fullScreen)) {
        mainWindow.setFullScreen(true);
        store.set("fullscreen", true);
      } else if (maximized) {
        mainWindow.maximize();
      }"""
    if target_show in content:
        content = content.replace(target_show, replacement_show, 1)
        print("[✓] Patch Real Full Screen Startup macOS aplicado.")
    elif 'store.get("fullscreen", process.platform === "darwin")' in content:
        print("[-] Patch Real Full Screen Startup macOS já presente.")

    with open(main_js_path, "w", encoding="utf-8") as f:
        f.write(content)
    return True

def patch_preload(preload_js_path):
    if not os.path.exists(preload_js_path):
        print(f"[!] Erro: Arquivo {preload_js_path} não encontrado.")
        return False

    with open(preload_js_path, "r", encoding="utf-8") as f:
        content = f.read()

    target = """const ipc = {
  removeAllListeners,
  removeListener,
  send
};"""

    replacement = """const on = (channel, listener) => {
  electron.ipcRenderer.on(channel, listener);
  return () => electron.ipcRenderer.removeListener(channel, listener);
};
const ipc = {
  removeAllListeners,
  removeListener,
  send,
  on
};"""

    target_browser = """const browser = {
  clearCache,
  devtools,
  exit,
  maximize,
  minimize,
  quit: quit$2,
  unmaximize
};"""

    replacement_browser = """const setFullScreen = (flag) => {
  electron.ipcRenderer.send("window-set-fullscreen", flag);
};
const toggleFullScreen = () => {
  electron.ipcRenderer.send("window-toggle-fullscreen");
};
const isFullScreen = () => {
  return electron.ipcRenderer.invoke("window-is-fullscreen");
};
const browser = {
  clearCache,
  devtools,
  exit,
  maximize,
  minimize,
  quit: quit$2,
  unmaximize,
  setFullScreen,
  toggleFullScreen,
  isFullScreen
};"""

    if target_browser in content:
        content = content.replace(target_browser, replacement_browser, 1)
        print("[✓] Patch browser.setFullScreen aplicado em out/preload/index.js.")
    elif "setFullScreen" in content:
        print("[-] Patch browser.setFullScreen já presente em out/preload/index.js.")

    if target in content:
        content = content.replace(target, replacement, 1)
        print("[✓] Patch aplicado em out/preload/index.js com sucesso.")
    elif "on: (channel, listener)" in content or "const ipc = {\n  removeAllListeners,\n  removeListener,\n  send,\n  on" in content:
        print("[-] Patch já presente em out/preload/index.js.")
    else:
        print("[!] Aviso: Target não encontrado em out/preload/index.js.")

    with open(preload_js_path, "w", encoding="utf-8") as f:
        f.write(content)
    return True

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: python3 patch_main.py <caminho_out_main_index.js> <caminho_out_preload_index.js>")
        sys.exit(1)
    patch_main(sys.argv[1])
    patch_preload(sys.argv[2])
