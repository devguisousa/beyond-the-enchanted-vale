#!/bin/bash
# Monta a cena e roda os testes: todos, ou só os de cena cujo nome casa com o filtro.
# Uso: ./testar.sh [filtro]     Ex.: ./testar.sh "RodaDeFeiticos|CargaMostra"
#      ./testar.sh --mouse   só o teste do clique, que precisa de janela: a Unity abre sozinha e fecha no fim.
# Resultados e capturas ficam em Jogo/Logs/testes (fora do git).
J="$(cd "$(dirname "$0")" && pwd)"; U="${UNITY:-$HOME/Unity/Hub/Editor/6000.3.31f1/Editor/Unity}"; W="$J/Logs/testes"
rm -rf "$W"; mkdir -p "$W/shots"
exec 9>"$J/Logs/unity.lock"; flock 9
if [ "$1" = "--mouse" ]; then
  timeout -k 10 600 "$U" -projectPath "$J" -runTests -testPlatform PlayMode -testFilter "EnchantedVale.Tests.ValleyRoadTests.CliqueDoMouseFuncionaNoMenuENoInventario" -testResults "$W/mouse.xml" -logFile "$W/mouse.log"
  grep -oE '<test-case [^>]*' "$W/mouse.xml" | grep -oE ' result="[^"]*"'; exit
fi
timeout -k 10 1200 "$U" -batchmode -quit -projectPath "$J" -executeMethod EnchantedVale.EditorTools.ValleyRoadBuilder.Build -logFile "$W/build.log"; echo "cena: $?"
grep -hE "error CS|Exception:|\[Vale\]|\.(uss|uxml|tss).*([Ee]rror|[Ww]arning)" "$W/build.log" | sort -u | head -20
grep -q "\[Vale\] Cena" "$W/build.log" || exit 1
timeout -k 10 400 "$U" -batchmode -projectPath "$J" -runTests -testPlatform EditMode -testResults "$W/EditMode.xml" -logFile "$W/EditMode.log"
F=(); [ -n "$1" ] && F=(-testFilter "$1")
VALE_SHOTS="$W/shots" timeout -k 10 3600 "$U" -batchmode -projectPath "$J" -runTests -testPlatform PlayMode "${F[@]}" -testResults "$W/PlayMode.xml" -logFile "$W/PlayMode.log"
python3 - "$W" <<'P'
import os, sys, xml.etree.ElementTree as E
for m in ("EditMode", "PlayMode"):
    p = f"{sys.argv[1]}/{m}.xml"
    if not os.path.exists(p):
        print(m, "SEM RESULTADO"); continue
    r = E.parse(p).getroot(); print(m, r.get("result"), r.get("passed") + "/" + r.get("total"))
    for t in r.iter("test-case"):
        if t.get("result") != "Passed":
            print("  ", t.get("result"), t.get("name"), (t.findtext(".//message") or "")[:500], (t.findtext(".//stack-trace") or "")[:300])
P
