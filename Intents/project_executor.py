"""Project Executor - Create Projects (Flutter, .NET, React, Python, Node)"""

from pathlib import Path
from typing import Dict, Any
import sys
import subprocess
import os
import platform

sys.path.append(str(Path(__file__).parent.parent))

from Core.executor_registry import register_executor
from Core.utils import format_response, logger
from Database.db_manager import db

# File browser dialog
try:
    import tkinter as tk
    from tkinter import filedialog
    FILE_DIALOG_AVAILABLE = True
except ImportError:
    FILE_DIALOG_AVAILABLE = False


@register_executor("project")
def project_executor(intent: Dict[str, Any]) -> Dict[str, Any]:
    """Execute project creation commands"""
    action = intent.get("action", "")
    
    if action == "create_project":
        return _create_project(intent)
    else:
        return format_response(False, f"Unknown project action: {action}")


def _create_project(intent: Dict[str, Any]) -> Dict[str, Any]:
    """Create a new project"""
    project_type = intent.get("project_type", "").lower()
    project_name = intent.get("target", "")
    
    if not project_name:
        return format_response(False, "Please provide a project name")
    
    # Normalize project type
    if project_type in ["dotnet", ".net", "net"]:
        project_type = "dotnet"
    elif project_type in ["node", "nodejs", "node.js"]:
        project_type = "node"
    
    try:
        # Use file browser dialog to select directory
        if FILE_DIALOG_AVAILABLE and platform.system() == "Windows":
            root = tk.Tk()
            root.withdraw()  # Hide main window
            root.attributes('-topmost', True)  # Bring to front
            
            print(f"📁 Please select the directory where you want to create '{project_name}'...")
            selected_dir = filedialog.askdirectory(
                title=f"Select directory for {project_name}",
                initialdir=os.path.join(os.getcwd(), "Jarvis_Projects")
            )
            root.destroy()
            
            if not selected_dir:
                return format_response(False, "Project creation cancelled - no directory selected")
            
            project_path = os.path.join(selected_dir, project_name)
        else:
            # Fallback to text input
            default_path = os.path.join(os.getcwd(), "Jarvis_Projects", project_name)
            try:
                user_path = input(f"📁 Enter project path (default: {default_path}): ").strip()
                if not user_path:
                    user_path = default_path
                else:
                    # Expand user path if relative
                    if not os.path.isabs(user_path):
                        user_path = os.path.join(os.getcwd(), user_path)
                project_path = os.path.join(user_path, project_name) if not user_path.endswith(project_name) else user_path
            except (EOFError, KeyboardInterrupt):
                return format_response(False, "Project creation cancelled")
        
        if os.path.exists(project_path):
            return format_response(False, f"Project path already exists: {project_path}")
        
        # Ensure parent directory exists
        parent_dir = os.path.dirname(project_path)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)
        
        # Create project based on type
        if project_type == "flutter":
            result = _create_flutter_project(project_path, project_name)
        elif project_type == "dotnet":
            # Prompt for .NET template
            result = _create_dotnet_project(project_path, project_name)
        elif project_type == "react":
            result = _create_react_project(project_path, project_name)
        elif project_type == "python":
            result = _create_python_project(project_path, project_name)
        elif project_type == "node":
            result = _create_node_project(project_path, project_name)
        else:
            return format_response(False, f"Unsupported project type: {project_type}")
        
        if result:
            db.add_project(project_name, project_type, project_path)
            return format_response(True, f"Created {project_type} project: {project_name} at {project_path}")
        else:
            return format_response(False, f"Failed to create {project_type} project")
            
    except Exception as e:
        logger.error(f"Project creation error: {e}")
        return format_response(False, f"Error: {str(e)}")


def _create_flutter_project(path: str, name: str) -> bool:
    """Create Flutter project with complete structure"""
    try:
        # Try using flutter create command first
        parent_dir = os.path.dirname(path)
        if not parent_dir:
            parent_dir = os.getcwd()
        
        # Create project in temp location first, then move
        import tempfile
        import shutil
        temp_dir = tempfile.mkdtemp()
        temp_project_path = os.path.join(temp_dir, name)
        
        print(f"\nCreating Flutter project '{name}' with flutter CLI (this may take a minute)...")
        result = subprocess.run(
            ["flutter", "create", "--project-name", name, "--platforms", "android,ios,web", temp_project_path],
            cwd=parent_dir,
            check=False,  # Don't raise on error, check manually
            capture_output=True,
            text=True,
            timeout=300  # 5 minutes for full project creation
        )
        
        # Check if Flutter CLI succeeded
        if result.returncode != 0:
            logger.warning(f"Flutter CLI failed with return code {result.returncode}")
            logger.warning(f"Error output: {result.stderr}")
            raise subprocess.CalledProcessError(result.returncode, "flutter", result.stderr)
        
        # Move to final location
        if os.path.exists(path):
            shutil.rmtree(path)
        shutil.move(temp_project_path, path)
        shutil.rmtree(temp_dir, ignore_errors=True)
        
        # Verify project was created correctly with all platforms
        android_exists = os.path.exists(os.path.join(path, "android", "app"))
        ios_exists = os.path.exists(os.path.join(path, "ios", "Runner"))
        web_exists = os.path.exists(os.path.join(path, "web", "index.html"))
        lib_exists = os.path.exists(os.path.join(path, "lib", "main.dart"))
        
        if lib_exists and android_exists and ios_exists and web_exists:
            print(f"✓ Flutter project created successfully with all platforms!")
            return True
        else:
            logger.warning(f"Flutter project structure incomplete - lib: {lib_exists}, android: {android_exists}, ios: {ios_exists}, web: {web_exists}")
            logger.warning("Creating complete fallback structure...")
            raise subprocess.CalledProcessError(1, "flutter", "Structure incomplete")
    except (FileNotFoundError, subprocess.TimeoutExpired, subprocess.CalledProcessError) as e:
        logger.warning(f"Flutter CLI not found or failed ({type(e).__name__}). Creating complete Flutter project structure...")
        # Fallback: create complete structure
        import shutil
        
        # Remove if exists
        if os.path.exists(path):
            shutil.rmtree(path)
        
        # Create base directory first
        os.makedirs(path, exist_ok=True)
        
        # Define all directory paths
        lib_dir = os.path.join(path, "lib")
        test_dir = os.path.join(path, "test")
        android_dir = os.path.join(path, "android")
        ios_dir = os.path.join(path, "ios")
        web_dir = os.path.join(path, "web")
        
        # Create all base directories first
        try:
            os.makedirs(lib_dir, exist_ok=True)
            os.makedirs(test_dir, exist_ok=True)
            os.makedirs(android_dir, exist_ok=True)
            os.makedirs(ios_dir, exist_ok=True)
            os.makedirs(web_dir, exist_ok=True)
        except Exception as dir_error:
            logger.error(f"Failed to create directories: {dir_error}")
            raise
        
        # Create complete Android structure
        android_app_dir = os.path.join(android_dir, "app", "src", "main")
        android_res_dir = os.path.join(android_app_dir, "res")
        android_values_dir = os.path.join(android_res_dir, "values")
        android_mipmap_dir = os.path.join(android_res_dir, "mipmap-hdpi")
        android_drawable_dir = os.path.join(android_res_dir, "drawable")
        os.makedirs(android_app_dir, exist_ok=True)
        os.makedirs(android_values_dir, exist_ok=True)
        os.makedirs(android_mipmap_dir, exist_ok=True)
        os.makedirs(android_drawable_dir, exist_ok=True)
        
        # AndroidManifest.xml
        with open(os.path.join(android_app_dir, "AndroidManifest.xml"), "w", encoding="utf-8") as f:
            f.write(f'''<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    package="com.example.{name.lower().replace('-', '_')}">
    <application
        android:label="{name}"
        android:name="\\(applicationName)"
        android:icon="@mipmap/ic_launcher">
        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:launchMode="singleTop"
            android:theme="@style/LaunchTheme"
            android:configChanges="orientation|keyboardHidden|keyboard|screenSize|smallestScreenSize|locale|layoutDirection|fontScale|screenLayout|density|uiMode"
            android:hardwareAccelerated="true"
            android:windowSoftInputMode="adjustResize">
            <meta-data
              android:name="io.flutter.embedding.android.NormalTheme"
              android:resource="@style/NormalTheme"
              />
            <intent-filter>
                <action android:name="android.intent.action.MAIN"/>
                <category android:name="android.intent.category.LAUNCHER"/>
            </intent-filter>
        </activity>
        <meta-data
            android:name="io.flutter.embedding.android.SplashScreenDrawable"
            android:resource="@drawable/launch_background"
            />
    </application>
</manifest>
''')
        
        # MainActivity.kt
        main_activity_dir = os.path.join(android_app_dir, "kotlin", "com", "example", name.lower().replace('-', '_'))
        os.makedirs(main_activity_dir, exist_ok=True)
        with open(os.path.join(main_activity_dir, "MainActivity.kt"), "w", encoding="utf-8") as f:
            f.write(f'''package com.example.{name.lower().replace('-', '_')}

import io.flutter.embedding.android.FlutterActivity

class MainActivity: FlutterActivity() {{
}}
''')
        
        # build.gradle (app level)
        android_app_build = os.path.join(android_dir, "app", "build.gradle")
        os.makedirs(os.path.dirname(android_app_build), exist_ok=True)
        with open(android_app_build, "w", encoding="utf-8") as f:
            f.write(f'''plugins {{
    id "com.android.application"
    id "kotlin-android"
    id "dev.flutter.flutter-gradle-plugin"
}}

def localProperties = new Properties()
def localPropertiesFile = rootProject.file('local.properties')
if (localPropertiesFile.exists()) {{
    localPropertiesFile.withReader('UTF-8') {{ reader ->
        localProperties.load(reader)
    }}
}}

def flutterVersionCode = localProperties.getProperty('flutter.versionCode')
if (flutterVersionCode == null) {{
    flutterVersionCode = '1'
}}

def flutterVersionName = localProperties.getProperty('flutter.versionName')
if (flutterVersionName == null) {{
    flutterVersionName = '1.0'
}}

android {{
    namespace "com.example.{name.lower().replace('-', '_')}"
    compileSdk flutter.compileSdkVersion
    ndkVersion flutter.ndkVersion

    compileOptions {{
        sourceCompatibility JavaVersion.VERSION_1_8
        targetCompatibility JavaVersion.VERSION_1_8
    }}

    kotlinOptions {{
        jvmTarget = '1.8'
    }}

    sourceSets {{
        main.java.srcDirs += 'src/main/kotlin'
    }}

    defaultConfig {{
        applicationId "com.example.{name.lower().replace('-', '_')}"
        minSdk flutter.minSdkVersion
        targetSdk flutter.targetSdkVersion
        versionCode flutterVersionCode.toInteger()
        versionName flutterVersionName
    }}

    buildTypes {{
        release {{
            signingConfig signingConfigs.debug
        }}
    }}
}}

flutter {{
    source '../..'
}}
''')
        
        # build.gradle (project level)
        android_build = os.path.join(android_dir, "build.gradle")
        with open(android_build, "w", encoding="utf-8") as f:
            f.write('''buildscript {
    ext.kotlin_version = '1.7.10'
    repositories {
        google()
        mavenCentral()
    }

    dependencies {
        classpath 'com.android.tools.build:gradle:7.3.0'
        classpath "org.jetbrains.kotlin:kotlin-gradle-plugin:$kotlin_version"
    }
}

allprojects {
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.buildDir = '../build'
subprojects {
    project.buildDir = "${rootProject.buildDir}/${project.name}"
}
subprojects {
    project.evaluationDependsOn(':app')
}

tasks.register("clean", Delete) {
    delete rootProject.buildDir
}
''')
        
        # settings.gradle
        android_settings = os.path.join(android_dir, "settings.gradle")
        with open(android_settings, "w", encoding="utf-8") as f:
            f.write('''include ':app'

def localPropertiesFile = new File(rootProject.projectDir, "local.properties")
def properties = new Properties()

assert localPropertiesFile.exists()
localPropertiesFile.withReader("UTF-8") { reader -> properties.load(reader) }

def flutterSdkPath = properties.getProperty("flutter.sdk")
assert flutterSdkPath != null, "flutter.sdk not set in local.properties"
apply from: "$flutterSdkPath/packages/flutter_tools/gradle/app_plugin_loader.gradle"
''')
        
        # gradle.properties
        android_gradle_props = os.path.join(android_dir, "gradle.properties")
        with open(android_gradle_props, "w", encoding="utf-8") as f:
            f.write('''org.gradle.jvmargs=-Xmx1536M
android.useAndroidX=true
android.enableJetifier=true
''')
        
        # Create complete iOS structure
        ios_runner_dir = os.path.join(ios_dir, "Runner")
        os.makedirs(ios_runner_dir, exist_ok=True)
        
        # Info.plist
        with open(os.path.join(ios_runner_dir, "Info.plist"), "w", encoding="utf-8") as f:
            f.write(f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>CFBundleDevelopmentRegion</key>
	<string>$(DEVELOPMENT_LANGUAGE)</string>
	<key>CFBundleDisplayName</key>
	<string>{name}</string>
	<key>CFBundleExecutable</key>
	<string>$(EXECUTABLE_NAME)</string>
	<key>CFBundleIdentifier</key>
	<string>$(PRODUCT_BUNDLE_IDENTIFIER)</string>
	<key>CFBundleInfoDictionaryVersion</key>
	<string>6.0</string>
	<key>CFBundleName</key>
	<string>{name}</string>
	<key>CFBundlePackageType</key>
	<string>APPL</string>
	<key>CFBundleShortVersionString</key>
	<string>$(FLUTTER_BUILD_NAME)</string>
	<key>CFBundleSignature</key>
	<string>????</string>
	<key>CFBundleVersion</key>
	<string>$(FLUTTER_BUILD_NUMBER)</string>
	<key>LSRequiresIPhoneOS</key>
	<true/>
	<key>UILaunchStoryboardName</key>
	<string>LaunchScreen</string>
	<key>UIMainStoryboardFile</key>
	<string>Main</string>
	<key>UISupportedInterfaceOrientations</key>
	<array>
		<string>UIInterfaceOrientationPortrait</string>
		<string>UIInterfaceOrientationLandscapeLeft</string>
		<string>UIInterfaceOrientationLandscapeRight</string>
	</array>
	<key>UISupportedInterfaceOrientations~ipad</key>
	<array>
		<string>UIInterfaceOrientationPortrait</string>
		<string>UIInterfaceOrientationPortraitUpsideDown</string>
		<string>UIInterfaceOrientationLandscapeLeft</string>
		<string>UIInterfaceOrientationLandscapeRight</string>
	</array>
	<key>UIViewControllerBasedStatusBarAppearance</key>
	<false/>
	<key>CADisableMinimumFrameDurationOnPhone</key>
	<true/>
	<key>UIApplicationSupportsIndirectInputEvents</key>
	<true/>
</dict>
</plist>
''')
        
        # AppDelegate.swift
        with open(os.path.join(ios_runner_dir, "AppDelegate.swift"), "w", encoding="utf-8") as f:
            f.write('''import UIKit
import Flutter

@UIApplicationMain
@objc class AppDelegate: FlutterAppDelegate {
  override func application(
    _ application: UIApplication,
    didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]?
  ) -> Bool {
    GeneratedPluginRegistrant.register(with: self)
    return super.application(application, didFinishLaunchingWithOptions: launchOptions)
  }
}
''')
        
        # Create complete Web structure
        # Ensure web directory exists (double-check with absolute path)
        web_dir_abs = os.path.abspath(web_dir)
        if not os.path.exists(web_dir_abs):
            try:
                os.makedirs(web_dir_abs, exist_ok=True)
            except Exception as web_dir_error:
                logger.error(f"Failed to create web directory {web_dir_abs}: {web_dir_error}")
                return False
        
        web_index = os.path.join(web_dir_abs, "index.html")
        try:
            with open(web_index, "w", encoding="utf-8") as f:
                f.write(f'''<!DOCTYPE html>
<html>
<head>
  <base href="$FLUTTER_BASE_HREF">
  <meta charset="UTF-8">
  <meta content="IE=Edge" http-equiv="X-UA-Compatible">
  <meta name="description" content="A new Flutter project.">
  <meta name="apple-mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-status-bar-style" content="black">
  <meta name="apple-mobile-web-app-title" content="{name}">
  <link rel="apple-touch-icon" href="icons/Icon-192.png">
  <title>{name}</title>
  <link rel="manifest" href="manifest.json">
  <script>
    var serviceWorkerVersion = null;
    var scriptLoaded = false;
    function loadMainDartJs() {{
      if (scriptLoaded) {{
        return;
      }}
      scriptLoaded = true;
      var scriptTag = document.createElement('script');
      scriptTag.src = 'main.dart.js';
      scriptTag.type = 'application/javascript';
      document.body.append(scriptTag);
    }}

    if ('serviceWorker' in navigator) {{
      window.addEventListener('flutter-first-frame', function () {{
        navigator.serviceWorker.register('flutter_service_worker.js?v=${{serviceWorkerVersion}}');
      }});

      loadMainDartJs();
    }} else {{
      loadMainDartJs();
    }}
  </script>
</head>
<body>
  <script>
    window.addEventListener('load', function(ev) {{
      _flutter.loader.loadEntrypoint({{
        serviceWorker: {{
          serviceWorkerVersion: serviceWorkerVersion,
        }},
        onEntrypointLoaded: function(engineInitializer) {{
          engineInitializer.initializeEngine().then(function(appRunner) {{
            appRunner.runApp();
          }});
        }}
      }});
    }});
  </script>
</body>
</html>
''')
        except Exception as web_error:
            logger.error(f"Failed to create web/index.html: {web_error}")
            # Ensure directory exists and retry
            os.makedirs(web_dir_abs, exist_ok=True)
            try:
                with open(web_index, "w", encoding="utf-8") as f:
                    f.write(f'''<!DOCTYPE html>
<html>
<head>
  <base href="$FLUTTER_BASE_HREF">
  <meta charset="UTF-8">
  <title>{name}</title>
</head>
<body>
  <div id="flutter-app"></div>
  <script src="main.dart.js"></script>
</body>
</html>
''')
        
        web_manifest = os.path.join(web_dir_abs, "manifest.json")
        try:
            with open(web_manifest, "w", encoding="utf-8") as f:
                f.write(f'''{{
  "name": "{name}",
  "short_name": "{name}",
  "start_url": ".",
  "display": "standalone",
  "background_color": "#0175C2",
  "theme_color": "#0175C2",
  "description": "A new Flutter project.",
  "orientation": "portrait-primary",
  "prefer_related_applications": false,
  "icons": [
    {{
      "src": "icons/Icon-192.png",
      "sizes": "192x192",
      "type": "image/png"
    }},
    {{
      "src": "icons/Icon-512.png",
      "sizes": "512x512",
      "type": "image/png"
    }},
    {{
      "src": "icons/Icon-maskable-192.png",
      "sizes": "192x192",
      "type": "image/png",
      "purpose": "maskable"
    }},
    {{
      "src": "icons/Icon-maskable-512.png",
      "sizes": "512x512",
      "type": "image/png",
      "purpose": "maskable"
    }}
  ]
}}
''')
        except Exception as manifest_error:
            logger.error(f"Failed to create web/manifest.json: {manifest_error}")
            # Create minimal manifest
            os.makedirs(web_dir_abs, exist_ok=True)
            try:
                with open(web_manifest, "w", encoding="utf-8") as f:
                    f.write(f'{{"name": "{name}", "short_name": "{name}", "start_url": "."}}')
            except Exception:
                logger.error("Could not create minimal manifest.json")
        
        # Create web icons directory
        web_icons_dir = os.path.join(web_dir_abs, "icons")
        os.makedirs(web_icons_dir, exist_ok=True)
        # Create placeholder icon files (user can replace these)
        for icon_file in ["Icon-192.png", "Icon-512.png", "Icon-maskable-192.png", "Icon-maskable-512.png"]:
            icon_path = os.path.join(web_icons_dir, icon_file)
            # Create empty file as placeholder
            open(icon_path, "a").close()
        
        with open(os.path.join(path, "pubspec.yaml"), "w", encoding="utf-8") as f:
            f.write(f"""name: {name}
description: A new Flutter project.
version: 1.0.0+1

environment:
  sdk: '>=3.0.0 <4.0.0'

dependencies:
  flutter:
    sdk: flutter

dev_dependencies:
  flutter_test:
    sdk: flutter

flutter:
  uses-material-design: true
""")
        
        # Create .gitignore
        with open(os.path.join(path, ".gitignore"), "w", encoding="utf-8") as f:
            f.write("""# Miscellaneous
*.class
*.log
*.pyc
*.swp
.DS_Store
.atom/
.buildlog/
.history
.svn/
migrate_working_dir/

# IntelliJ related
*.iml
*.ipr
*.iws
.idea/

# The .vscode folder contains launch configuration and tasks you configure in
# VS Code which you may wish to be included in version control, so this line
# is commented out by default.
#.vscode/

# Flutter/Dart/Pub related
**/doc/api/
**/ios/Flutter/.last_build_id
.dart_tool/
.flutter-plugins
.flutter-plugins-dependencies
.packages
.pub-cache/
.pub/
/build/

# Symbolication related
app.*.symbols

# Obfuscation related
app.*.map.json

# Android Studio will place build artifacts here
/android/app/debug
/android/app/profile
/android/app/release
""")
        
        # Create README
        with open(os.path.join(path, "README.md"), "w", encoding="utf-8") as f:
            f.write(f"""# {name}

A new Flutter project.

## Getting Started

This project is a starting point for a Flutter application.

A few resources to get you started:

- [Lab: Write your first Flutter app](https://docs.flutter.dev/get-started/codelab)
- [Cookbook: Useful Flutter samples](https://docs.flutter.dev/cookbook)

For help getting started with Flutter development, view the
[online documentation](https://docs.flutter.dev/).
""")
        
        # Create analysis_options.yaml
        with open(os.path.join(path, "analysis_options.yaml"), "w", encoding="utf-8") as f:
            f.write("""include: package:flutter_lints/flutter.yaml

linter:
  rules:
    prefer_const_constructors: true
    prefer_const_literals_to_create_immutables: true
""")
        
        with open(os.path.join(lib_dir, "main.dart"), "w", encoding="utf-8") as f:
            f.write(f"""import 'package:flutter/material.dart';

void main() {{
  runApp(const MyApp());
}}

class MyApp extends StatelessWidget {{
  const MyApp({{super.key}});

  @override
  Widget build(BuildContext context) {{
    return MaterialApp(
      title: '{name}',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.deepPurple),
        useMaterial3: true,
      ),
      home: const MyHomePage(title: '{name} Home Page'),
    );
  }}
}}

class MyHomePage extends StatefulWidget {{
  const MyHomePage({{super.key, required this.title}});
  final String title;

  @override
  State<MyHomePage> createState() => _MyHomePageState();
}}

class _MyHomePageState extends State<MyHomePage> {{
  int _counter = 0;

  void _incrementCounter() {{
    setState(() {{
      _counter++;
    }});
  }}

  @override
  Widget build(BuildContext context) {{
    return Scaffold(
      appBar: AppBar(
        backgroundColor: Theme.of(context).colorScheme.inversePrimary,
        title: Text(widget.title),
      ),
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: <Widget>[
            const Text(
              'You have pushed the button this many times:',
            ),
            Text(
              '$_counter',
              style: Theme.of(context).textTheme.headlineMedium,
            ),
          ],
        ),
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: _incrementCounter,
        tooltip: 'Increment',
        child: const Icon(Icons.add),
      ),
    );
  }}
}}
""")
        
        # Create test file
        with open(os.path.join(test_dir, "widget_test.dart"), "w", encoding="utf-8") as f:
            f.write(f"""import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:{name}/main.dart';

void main() {{
  testWidgets('Counter increments smoke test', (WidgetTester tester) async {{
    // Build our app and trigger a frame.
    await tester.pumpWidget(const MyApp());

    // Verify that our counter starts at 0.
    expect(find.text('0'), findsOneWidget);
    expect(find.text('1'), findsNothing);

    // Tap the '+' icon and trigger a frame.
    await tester.tap(find.byIcon(Icons.add));
    await tester.pump();

    // Verify that our counter has incremented.
    expect(find.text('0'), findsNothing);
    expect(find.text('1'), findsOneWidget);
  }});
}}
""")
        
        return True
    except Exception as e:
        logger.error(f"Flutter project creation failed: {e}")
        return False


def _create_dotnet_project(path: str, name: str) -> bool:
    """Create .NET project with template selection"""
    # Common templates - always show these
    common_templates = {
        "1": ("console", "Console Application"),
        "2": ("classlib", "Class Library"),
        "3": ("web", "ASP.NET Core Web App"),
        "4": ("mvc", "ASP.NET Core MVC"),
        "5": ("webapi", "ASP.NET Core Web API"),
        "6": ("blazor", "Blazor Server App"),
        "7": ("xunit", "xUnit Test Project"),
        "8": ("nunit", "NUnit Test Project")
    }
    
    print("\n" + "="*60)
    print("Available .NET Templates:")
    print("="*60)
    for key, (template, desc) in common_templates.items():
        print(f"  {key}. {desc} ({template})")
    print("="*60)
    
    try:
        template_choice = input("\nSelect template (1-8, or enter template name, default=1): ").strip()
        
        if template_choice in common_templates:
            template = common_templates[template_choice][0]
        elif template_choice:
            template = template_choice
        else:
            template = "console"  # Default
            print("Using default template: console")
    except (EOFError, KeyboardInterrupt):
        template = "console"
        print("Using default template: console")
    
    try:
        # Try using dotnet CLI
        parent_dir = os.path.dirname(path)
        if not parent_dir:
            parent_dir = os.getcwd()
        
        print(f"\nCreating .NET {template} project '{name}'...")
        result = subprocess.run(
            ["dotnet", "new", template, "-n", name, "-o", path],
            cwd=parent_dir,
            check=True,
            capture_output=True,
            text=True,
            timeout=120
        )
        print(f"✓ Project created successfully!")
        return True
    except FileNotFoundError:
        logger.warning(".NET CLI not found. Creating basic .NET project structure...")
        # Fallback: create basic structure
        os.makedirs(path, exist_ok=True)
        with open(os.path.join(path, f"{name}.csproj"), "w", encoding="utf-8") as f:
            f.write(f'''<Project Sdk="Microsoft.NET.Sdk">

  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net8.0</TargetFramework>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>enable</Nullable>
  </PropertyGroup>

</Project>
''')
        with open(os.path.join(path, "Program.cs"), "w", encoding="utf-8") as f:
            f.write(f'''// {name} - .NET Project
using System;

namespace {name};

class Program
{{
    static void Main(string[] args)
    {{
        Console.WriteLine("Hello from {name}!");
    }}
}}
''')
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f".NET project creation failed: {e.stderr}")
        return False


def _create_react_project(path: str, name: str) -> bool:
    """Create React project"""
    try:
        # Try using create-react-app
        parent_dir = os.path.dirname(path)
        if not parent_dir:
            parent_dir = os.getcwd()
        
        result = subprocess.run(
            ["npx", "create-react-app", name, "--yes"],
            cwd=parent_dir,
            check=True,
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
        # Move created project to desired path if different
        created_path = os.path.join(parent_dir, name)
        if created_path != path and os.path.exists(created_path):
            import shutil
            if os.path.exists(path):
                shutil.rmtree(path)
            shutil.move(created_path, path)
        return True
    except FileNotFoundError:
        logger.warning("Node.js/npx not found. Creating basic React project structure...")
        # Fallback: create basic structure
        os.makedirs(path, exist_ok=True)
        src_dir = os.path.join(path, "src")
        public_dir = os.path.join(path, "public")
        os.makedirs(src_dir, exist_ok=True)
        os.makedirs(public_dir, exist_ok=True)
        
        with open(os.path.join(path, "package.json"), "w", encoding="utf-8") as f:
            f.write(f'''{{
  "name": "{name}",
  "version": "1.0.0",
  "private": true,
  "dependencies": {{
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-scripts": "5.0.1"
  }},
  "scripts": {{
    "start": "react-scripts start",
    "build": "react-scripts build",
    "test": "react-scripts test",
    "eject": "react-scripts eject"
  }},
  "eslintConfig": {{
    "extends": [
      "react-app"
    ]
  }},
  "browserslist": {{
    "production": [
      ">0.2%",
      "not dead",
      "not op_mini all"
    ],
    "development": [
      "last 1 chrome version",
      "last 1 firefox version",
      "last 1 safari version"
    ]
  }}
}}
''')
        with open(os.path.join(path, "public", "index.html"), "w", encoding="utf-8") as f:
            f.write(f'''<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{name}</title>
  </head>
  <body>
    <noscript>You need to enable JavaScript to run this app.</noscript>
    <div id="root"></div>
  </body>
</html>
''')
        with open(os.path.join(path, "src", "index.js"), "w", encoding="utf-8") as f:
            f.write(f'''import React from 'react';
import ReactDOM from 'react-dom/client';
import './index.css';
import App from './App';

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
''')
        with open(os.path.join(path, "src", "App.js"), "w", encoding="utf-8") as f:
            f.write(f'''import React from 'react';
import './App.css';

function App() {{
  return (
    <div className="App">
      <header className="App-header">
        <h1>Welcome to {name}</h1>
        <p>Edit src/App.js to get started.</p>
      </header>
    </div>
  );
}}

export default App;
''')
        with open(os.path.join(path, "src", "index.css"), "w", encoding="utf-8") as f:
            f.write('''body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen',
    'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue',
    sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}
''')
        with open(os.path.join(path, "src", "App.css"), "w", encoding="utf-8") as f:
            f.write('''.App {
  text-align: center;
}

.App-header {
  background-color: #282c34;
  padding: 20px;
  color: white;
}
''')
        return True
    except subprocess.TimeoutExpired:
        logger.error("React project creation timed out")
        return False
    except subprocess.CalledProcessError as e:
        logger.error(f"React project creation failed: {e.stderr}")
        return False


def _create_python_project(path: str, name: str) -> bool:
    """Create Python project"""
    try:
        os.makedirs(path, exist_ok=True)
        with open(os.path.join(path, "main.py"), "w") as f:
            f.write(f'"""\n{name} - Python Project\n"""\n\nif __name__ == "__main__":\n    print("Hello from {name}!")\n')
        with open(os.path.join(path, "requirements.txt"), "w") as f:
            f.write("# Project dependencies\n")
        return True
    except Exception as e:
        logger.error(f"Python project creation error: {e}")
        return False


def _create_node_project(path: str, name: str) -> bool:
    """Create Node.js project"""
    try:
        os.makedirs(path, exist_ok=True)
        with open(os.path.join(path, "package.json"), "w") as f:
            f.write(f'{{\n  "name": "{name}",\n  "version": "1.0.0",\n  "main": "index.js",\n  "scripts": {{\n    "start": "node index.js"\n  }}\n}}')
        with open(os.path.join(path, "index.js"), "w") as f:
            f.write(f'console.log("Hello from {name}!");\n')
        return True
    except Exception as e:
        logger.error(f"Node project creation error: {e}")
        return False
