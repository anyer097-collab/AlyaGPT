[app]

# (str) Title of your application
title = AlyaGPT

# (str) Package name
package.name = alyagpt

# (str) Package domain (needed for android/ios packaging)
package.domain = com.anyer.alyagpt

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let empty to include all the files)
source.include_exts = py,json,kv,db

# (list) Application requirements
requirements = python3,kivy==2.3.0,kivymd==1.2.0,requests,urllib3,chardet,idna,certifi

# (str) Custom source folders for requirements
# requirements.source.kivymd = ../kivymd

# (list) Supported orientations
orientation = portrait

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 0

# (string) Presplash background color
android.presplash_color = #FFC0CB

# (list) Permissions
android.permissions = INTERNET

# (int) Target Android API
android.api = 33

# (int) Minimum API your APK will support (Android 7.0 is API 24)
android.minapi = 24

# (str) Android NDK version to use
android.ndk = 25b

# (list) The Android archs to build for
android.archs = arm64-v8a, armeabi-v7a

# (bool) Enable AndroidX support
android.enable_androidx = True

# (str) Android app theme
android.apptheme = "@android:style/Theme.NoTitleBar"

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug)
log_level = 2

# (int) Display warning if buildozer is run as root
warn_on_root = 1
