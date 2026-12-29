#!/bin/bash
# Справочная библиотека редактора старая (2018), поэтому строки с новыми настройками пропускаются: их сверяет tools/ApiCheck
cd "$(dirname "$0")" && grep -v "NamedBuildTarget\|gcIncremental" ../../UnityProject/Assets/Scripts/Editor/ProjectSetup.cs > Ed.cs && dotnet build --no-incremental -v q 2>&1 | grep -E "error|Error" | sort -u | head -10
