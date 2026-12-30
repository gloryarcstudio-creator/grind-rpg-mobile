#!/bin/bash
# PILOT=1 — проверочная сборка с игроком-автоматом в /tmp/pilot, GAUGE=1 — с замером кадра в /tmp/gauge, обычная идёт в /tmp/web
# Обычно игра собирается в готовый машинный код: первая сборка идёт полторы минуты, зато игра открывается впятеро быстрее. QUICK=1 — сборка за 25 секунд, медленная в работе
O=/tmp/web; X="-p:RunAOTCompilation=true -p:IntermediateOutputPath=obj/aot/"; [ -n "$QUICK" ] && X=; [ -n "$PILOT" ] && { O=/tmp/pilot; X="-p:RunAOTCompilation=true -p:DefineConstants=PILOT -p:IntermediateOutputPath=obj/pilot/"; }
[ -n "$GAUGE" ] && { O=/tmp/gauge; mkdir -p /tmp/gauge_src; python3 "$(dirname "$0")/gauge.py" "$(dirname "$0")/../../UnityProject/Assets/Scripts/Game/GameRoot.cs" /tmp/gauge_src/GameRoot.cs /tmp/gauge_src/Gauge.cs; X="-p:Gauge=/tmp/gauge_src -p:IntermediateOutputPath=obj/gauge/"; }
cd "$(dirname "$0")" && cp -u ../../UnityProject/Assets/Resources/Icons/*.png wwwroot/icons/ && mkdir -p wwwroot/atlas && cp -u ../../UnityProject/Assets/Resources/Atlas/*.{jpg,png} wwwroot/atlas/ && mkdir -p wwwroot/skins && cp -u ../../UnityProject/Assets/Resources/Skins/*.jpg wwwroot/skins/ && mkdir -p wwwroot/far && cp -u ../../UnityProject/Assets/Resources/Far/*.png wwwroot/far/ && rm -rf $O/wwwroot/_framework && dotnet publish -c Release $X -o $O 2>&1 | grep -E "error|warn CS" | grep -v "Compiling\|\.bc" | sed 's/\[.*//' | sort -u | head -20; rm -rf $O/wwwroot/_framework/*.{gz,br} ; du -sh $O/wwwroot
# Имена с «_» на странице-артефакте заняты сервером, поэтому папка среды называется net
[ -d $O/wwwroot/_framework ] || { echo "НЕ СОБРАЛОСЬ"; exit 1; }
python3 pack.py $O/wwwroot/art && python3 pack_sound.py $O/wwwroot/art
rm -rf $O/wwwroot/net && mv $O/wwwroot/_framework $O/wwwroot/net
python3 slim.py $O/wwwroot
