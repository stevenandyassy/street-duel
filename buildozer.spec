[app]

# (str) Title of your application
title = 街头对决 StreetDuel

# (str) Package name
package.name = streetduel

# (str) Package domain (needed for android/ios packaging)
package.domain = org.streetduel

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let you add files/dirs)
source.include_exts = py,png,jpg,kv,atlas

# (list) List of inclusions using pattern matching
#source.include_patterns = assets/*,images/*.png

# (list) Source files to exclude (let you exclude files/dirs)
source.exclude_exts = spec,md,txt

# (list) List of directory to exclude in the source
source.exclude_dirs = tests, bin, .git, __pycache__, buildozer

# (str) Application versioning (method 1)
version = 1.0.0

# (str) Application versioning (method 2)
# version.regex = __version__ = ['"](.*)['"]
# version.filename = %(source.dir)s/main.py

# (list) Application requirements
# comma separated e.g. requirements = sqlite3,kivy
requirements = python3,kivy==2.3.1,hostpython3

# (str) Custom source folders for requirements
# requirements.custom_source = pip install --no-deps -r requirements.txt 2>/dev/null

# (list) Garden requirements
#garden_requirements = graph

# (str) Presplash of the application
presplash.filename = %(source.dir)s/presplash.png

# (str) Icon of the application
icon.filename = %(source.dir)s/icon.png

# (str) Supported orientation (one of landscape, sensor, portrait or all)
orientation = portrait

# (bool) Indicate if the application should be fullscreen
fullscreen = 1

# (bool) Enable the Android sleep on inactivity
# android.allow_sleep = True

# (list) Permissions for the application
android.permissions = VIBRATE

# (int) Minimum SDK version
android.minapi = 21

# (int) Target SDK version
android.api = 33

# (int) Android SDK version to use
# android.sdk = 20

# (str) Android NDK version to use
# android.ndk = 23b

# (bool) Android application is a game or not
# (uses the game key in the market)
android.game = 1

# (bool) If True, then also try to get the Android keyboard displayed
android.keyboard = 1

# (str) Android logcat filters
# android.logcat_filters = *:S python:D

# (bool) Android package with the debug symbols
android.debug_symbols = 0

# (str) Android architecture to use
android.archs = arm64-v8a

# (int) When Android version is higher than the target, the
# activity will be run in compatibility mode
# android.accept_android_sdk_deprecation = True

# (str) SQLite implementation to use (sqlite3, pysqlite2, sqlite2)
# android.sqlite_implementation = sqlite3

# (str) Android log line format
# android.log_line_format = %(asctime)s.%(msecs)03d %(levelname)-7s %(name)s: %(message)s

# (str) Android log date format
# android.log_date_format = %Y-%m-%d %H:%M:%S

# (str) FFmpeg support
# android.ffmpeg = false

# (list) Python for Android (p4a) specific extra arguments
# android.p4a_extra_args = --no-compile-pyo

# (str) Python interpreter (crystax or python)
android.python = python3

# (list) Android specific additional Java jar arguments
# android.add_jar = libs/android-support-v4.jar

# (str) Add a compile options. The available options are:
#   -O2, -Os, -O1, -O3 (default: -Os)
# android.compile_options = -Os

# (list) Android AAR libraries to add
# android.add_aar =

# (str) Java package name (to avoid conflict with other apps)
# android.package_name = org.streetduel.streetduel

# (str) The activity name for the app
# android.activity_name = org.streetduel.streetduel

# (list) Additional Java/Kotlin files to add
# android.add_src =

# (str) Android window layout
# android.window_layout = all

# (bool) If True, enables ANT encryption support
# android.ant_encryption = False

# (bool) If True, enables logcat
# android.logcat_on_error = True

# (str) Android pygments style for logcat
# android.logcat_style = friendly

# (str) Android theme to use
# android.theme = @android:style/Theme.NoTitleBar

# (str) Android window background color (hex)
android.window_background_color = 0F0F23

# (bool) Android splash screen
# android.splash = True

# (str) Android splash screen background color (hex)
# android.splash_bg_color = 0F0F23

# (str) Android splash screen text
# android.splash_text =

# (str) Android splash screen text color (hex)
# android.splash_text_color = FFFFFF

# (str) Android splash screen text size
# android.splash_text_size = 24

# (str) Android splash screen font
# android.splash_font =

# (bool) Android enable the local files
# android.local_files = False

# (bool) Android enable the local files
# android.use_p4a_legacy = False

# (str) iOS application icon
# ios.icon = icon.png

# (str) iOS application preset
# ios.presplash = presplash.png

# (str) iOS deployment target (Xcode version)
# ios.deployment_target = 15.0

# (str) iOS application code signing identity
# ios.codesign.identity =

# (str) iOS application code signing provisioning profile
# ios.codesign.provisioning_profile =


[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug)
log_level = 1

# (int) Number of parallel build jobs
parallel_build_jobs = 4

# (str) Path to build artifact (debug, release)
# build_dir = ./.buildozer

# (str) Path to build output (bin, apk, app)
# bin_dir = ./bin

# (str) Build platform (target)
# target = android

# (str) Target architecture
# target_arch = arm64-v8a

# (str) Path to a custom Android NDK
# android.ndk_path =

# (str) Path to a custom Android SDK
# android.sdk_path =

# (str) Path to a custom Ant
# android.ant_path =

# (str) Path to a custom Android NDK
# android.ndk_version = 25c

# (str) Path to a custom Android SDK
# android.sdk_version = 33

# (int) Android SDK build tools version
# android.build_tools_version = 33.0.2

# (bool) Use the Gradle build system (Android)
android.gradle_build = 1
