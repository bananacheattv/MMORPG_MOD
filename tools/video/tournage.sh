#!/usr/bin/env bash
# tournage.sh tiktok x 1080 1920 : tourne les plans de DevTikTok (sortie run/tiktok/*.mp4).
# Options par variables : EXTRA_JVM="-Dmmorpg.tiktok.only=drone,boss" NOCLICK=1 ; REC=1 enregistre aussi l'écran Xvfb dans OUT.
MODE=$1; OUT=$2; W=${3:-1280}; H=${4:-720}
cd "$(dirname "$0")/../.."
JDK=/opt/jdk25
export JAVA_HOME=$JDK XDG_RUNTIME_DIR=/tmp/xdg LIBGL_ALWAYS_SOFTWARE=1 MESA_GL_VERSION_OVERRIDE=4.5 MESA_GLSL_VERSION_OVERRIDE=450 SDL_VIDEO_FORCE_EGL=1
mkdir -p $XDG_RUNTIME_DIR run; chmod 700 $XDG_RUNTIME_DIR
export JAVA_TOOL_OPTIONS="${JAVA_TOOL_OPTIONS:-} -Dneoforge.disableBlaze3DValidation=true $EXTRA_JVM"
grep -q '^onboardAccessibility' run/options.txt 2>/dev/null && sed -i 's/^onboardAccessibility:.*/onboardAccessibility:false/' run/options.txt || echo onboardAccessibility:false >> run/options.txt
DISP=:77
Xvfb $DISP -screen 0 ${W}x${H}x24 +extension GLX +render -noreset >/tmp/xvfb.log 2>&1 &
XP=$!; sleep 2; export DISPLAY=$DISP
( for i in $(seq 1 12); do sleep 15; [ -z "$NOCLICK" ] && xdotool mousemove 485 410 click 1 2>/dev/null; done; xdotool mousemove $((W-5)) $((H-5)) ) &
( for i in $(seq 1 400); do sleep 5; for w in $(xdotool search --onlyvisible --name "." 2>/dev/null); do xdotool windowmove $w 0 0 2>/dev/null; done; done ) &
if [ -n "$REC" ]; then ffmpeg -y -loglevel error -f x11grab -framerate ${FPS:-30} -video_size ${W}x${H} -i $DISP -c:v libx264 -preset ultrafast -qp 0 "$OUT" & FP=$!; fi
timeout ${TMO:-1500} ./gradlew -Dorg.gradle.java.installations.paths=$JDK runClient -PfreshWorld -Pusername=VisualChecks -Pshowcase=$MODE > /tmp/client-$MODE.log 2>&1
[ -n "$REC" ] && kill -INT $FP; sleep 2; kill $XP
