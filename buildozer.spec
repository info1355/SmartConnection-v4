[app]
title = Smart Connection Assistant
package.name = smartconnection
package.domain = org.info1355
source.dir = .
source.include_exts = py,kv,txt,png,jpg,ttf
version = 4.0.0
requirements = python3,kivy,requests,certifi,arabic-reshaper,python-bidi
orientation = portrait
fullscreen = 0
android.permissions = INTERNET,ACCESS_NETWORK_STATE
android.api = 35
android.minapi = 23
android.archs = arm64-v8a, armeabi-v7a
android.allow_backup = True
android.accept_sdk_license = True
p4a.bootstrap = sdl2
[buildozer]
log_level = 2
warn_on_root = 1
