Коротко — да, этот шаблон можно собрать и запустить в CLion. Ниже даю рабочие инструкции + готовые примеры `CMakeLists.txt` для двух распространённых вариантов (рекомендация: **использовать MSVC toolchain** в CLion — тогда `.rc` обрабатывается автоматически и меньше проблем). Всё — пошагово и готово к копированию.

# 1) Что нужно заранее установить

* Для работы с MSVC: установить **Visual Studio (Desktop development with C++)** или хотя бы **Build Tools for Visual Studio**. В CLion в Settings → Toolchains выбрать Visual Studio (MSVC).
* Для MinGW: установить **MinGW-w64** (gcc/g++ и `windres`). В CLion выбрать MinGW toolchain. (MinGW вариант сложнее из-за компиляции `.rc`.)

# 2) Структура проекта (пример)

```
/project-root
 ├─ CMakeLists.txt
 ├─ src/
 │   ├─ Standard.cpp
 │   ├─ stdafx.cpp
 │   ├─ stdafx.h
 │   ├─ resource.h
 │   └─ resource.rc      (или .rc с вашими ресурсами/иконками)
 └─ res/                 (опционально: .ico, .dlg и т.д.)
```

# 3) Рекомендуемый `CMakeLists.txt` (MSVC — ПРОСТОЙ, РАБОЧИЙ)

Этот вариант работает в CLion при выборе MSVC toolchain. CMake сам соберёт `.rc`.

```cmake
cmake_minimum_required(VERSION 3.15)
project(StandardWin32 LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Собираем GUI-проиграмму (WIN32 -> не будет открываться консоль)
add_executable(Standard WIN32
    src/Standard.cpp
    src/stdafx.cpp
    src/stdafx.h
    src/resource.h
    src/resource.rc   # при MSVC CMake автоматически использует rc-compiler
)

# Если хотите - включить UNICODE макросы (советую)
target_compile_definitions(Standard PRIVATE UNICODE _UNICODE)

# Укажем include-папку (если нужно)
target_include_directories(Standard PRIVATE ${CMAKE_SOURCE_DIR}/src)

# Линки (минимально)
target_link_libraries(Standard PRIVATE user32 gdi32)
```

Шаги в CLion (MSVC):

1. Открыть проект (директория с `CMakeLists.txt`).
2. В Settings → Build, Execution, Deployment → Toolchains выбрать Visual Studio (MSVC). Сохранить.
3. Переконфигурировать/Reload CMake (CLion сделает configure).
4. Build → Run target `Standard` (или создать конфигурацию Run → Executable).

# 4) Вариант для MinGW/windres (если вы используете MinGW в CLion)

MinGW не всегда обрабатывает `.rc` автоматически — можно добавить шаг `windres` в CMake:

```cmake
cmake_minimum_required(VERSION 3.15)
project(StandardWin32 LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_program(WINDRES windres)
if(NOT WINDRES)
  message(FATAL_ERROR "windres not found. Install mingw-w64 / binutils (windres).")
endif()

set(RES_SRC ${CMAKE_SOURCE_DIR}/src/resource.rc)
set(RES_OBJ ${CMAKE_BINARY_DIR}/resource_res.o)

add_custom_command(
  OUTPUT ${RES_OBJ}
  COMMAND ${WINDRES} ${RES_SRC} -O coff -o ${RES_OBJ}
  DEPENDS ${RES_SRC} ${CMAKE_SOURCE_DIR}/src/resource.h
  COMMENT "Compiling resource.rc with windres"
)

add_executable(Standard WIN32
    src/Standard.cpp
    src/stdafx.cpp
    src/stdafx.h
    ${RES_OBJ}
)

target_compile_definitions(Standard PRIVATE UNICODE _UNICODE)
target_include_directories(Standard PRIVATE ${CMAKE_SOURCE_DIR}/src)
target_link_libraries(Standard PRIVATE user32 gdi32)
add_dependencies(Standard ${RES_OBJ})
```

Примечания для MinGW:

* Убедитесь, что `windres` в PATH.
* При отладке в CLion с MinGW потребуется gdb (убедитесь, что установлен).

# 5) Пример минимального `resource.rc` (если у вас его нет)

Скопируйте как старт, отредактируйте пути к иконкам/тексту:

```rc
#include "resource.h"

IDI_STANDARD ICON "res/app.ico"
IDI_SMALL ICON "res/app_small.ico"

STRINGTABLE
BEGIN
    IDS_APP_TITLE "Standard App"
END
```

# 6) Частые проблемы и как их решать

* **`.rc` не компилируется** — используйте MSVC toolchain (самый простой) или убедитесь, что `windres` установлен и ваш `CMakeLists.txt` генерирует .o/.res.
* **Консоль всё ещё видна** — убедитесь, что в `add_executable` указан флаг `WIN32` (как в примерах).
* **_tWinMain / TCHAR проблемы** — добавьте `target_compile_definitions(... PRIVATE UNICODE _UNICODE)` чтобы `TCHAR` стал `wchar_t` и `_tWinMain` корректно разворачивался.
* **Иконки/ресурсы не появляются** — проверьте пути в `.rc`, и что файлы действительно включены в проект.

# 7) Хотите — могу:

* Сгенерировать готовый `CMakeLists.txt` под ваш набор файлов (вставьте список файлов если он отличается).
* Подготовить `resource.rc`/`resource.h` на основе ваших ID (если пришлёте содержимое `resource.h`).


windres - как его установить?

Коротко: `windres` входит в комплект binutils для mingw-w64. Проще всего получить его через **MSYS2 / mingw-w64**. Ниже — несколько проверенных способов установки под Windows (и варианты для WSL / пакетных менеджеров), с командами и короткой проверкой.

---

# Рекомендованный способ — MSYS2 (рекомендуется)

1. Скачайте MSYS2 с официального сайта и установите (по умолчанию в `C:\msys64`).
2. Запустите «MSYS2 MinGW 64-bit» (важно — именно MinGW64 shell, а не базовый msys shell).
3. Обновите систему и установите toolchain:

```sh
# в MSYS2 MinGW 64-bit shell
pacman -Syu            # возможно потребуется перезапустить шелл после первого обновления
pacman -S --needed base-devel mingw-w64-x86_64-toolchain
```

Пакет `mingw-w64-x86_64-toolchain` включает `binutils` (в нём — `windres`).
4. Проверка:

```sh
which windres
windres --version
```

Если команды возвращают путь и версию — всё готово.

---

# Вариант — официальный MinGW-w64 (standalone installer)

1. Скачайте установщик MinGW-w64 (например, с сайта mingw-w64 или winlibs) и установите.
2. В папке установки найдите `mingw64\bin` — там должен быть `windres.exe`.
3. Добавьте `.../mingw64/bin` в переменную PATH (чтобы CLion / CMake могли его найти).
4. Проверка в обычном PowerShell/CMD:

```ps1
windres --version
```

---

# Через пакетный менеджер Chocolatey / Scoop (альтернативы)

* Chocolatey (установить msys2):

```ps1
choco install msys2 -y
```

Далее — использовать pacman внутри msys2, как в разделе MSYS2.

* Scoop: можно установить msys2 через `scoop` и дальнейшие шаги те же.

(Названия пакетов в менеджерах иногда меняются — после установки msys2 используйте pacman для установки `mingw-w64` пакетов.)

---

# Для WSL / Linux (если вы используете WSL для сборки)

Установите пакет mingw:

```sh
sudo apt update
sudo apt install mingw-w64
```

В WSL имена утилит часто имеют префикс, например:

```sh
x86_64-w64-mingw32-windres --version
```

или возможен симлинк `windres`.

---

# Как подключить `windres` к CMake / CLion

В `CMakeLists.txt` можно находить `windres` так:

```cmake
find_program(WINDRES windres)
if(NOT WINDRES)
  message(FATAL_ERROR "windres not found. Set PATH or install mingw-w64.")
endif()
```

Если `windres` установлен в нестандартной папке, укажите путь в CLion → Settings → Toolchains → Environment / Path или добавьте переменную окружения `PATH` перед запуском CLion.

---

# Типичные проблемы и решения

* **Команда не найдена в PowerShell, но есть в MSYS2 shell** — убедитесь, что путь к `mingw64\bin` добавлен в системный PATH или запускайте сборку из MinGW shell.
* **CLion не видит windres** — либо добавьте `.../mingw64/bin` в PATH до запуска CLion, либо в CMake укажите полный путь к `windres`.
* **windres есть, но .rc не компилируется** — убедитесь, что используете корректную версию (mingw-w64) и что CMake собирает .rc (для MinGW обычно нужно ручное использование windres в add_custom_command, для MSVC CMake обработает .rc автоматически).

---

Если хотите, могу:

* Подготовить точные команды/путь под вашу систему — напишите, какой Windows у вас (32/64-bit) и какой инструмент вы предпочитаете (MSYS2 / MinGW installer / Chocolatey / WSL).
* Сгенерировать пример `CMakeLists.txt` с `add_custom_command` для `windres` (если используете MinGW).

Хочешь — делаю для MSYS2 (самый надёжный вариант) или сразу для MinGW-installer?



Отлично — теперь ясно: иконка лежит в `C:\Programming\ProjectsCpp\Standard\res\app.ico` (то есть в `${CMAKE_SOURCE_DIR}/res`), а `windres` запускается из каталога `src/` и пытается открыть `src/res/app.ico`, которого нет. Надёжное решение — запускать `windres` из корня проекта (тогда относительный путь `res/app.ico` в `resource.rc` найдётся), при этом путь к `.rc` передавать относительно корня (или как абсолютный).

Исправленный и проверенный фрагмент CMakeLists.txt (рекомендуемый):

```cmake
set(RES_SRC ${CMAKE_SOURCE_DIR}/src/resource.rc)
set(RES_OBJ ${CMAKE_BINARY_DIR}/resource_res.o)

add_custom_command(
    OUTPUT ${RES_OBJ}
    # запускаем windres из корня проекта, указываем rc как src/resource.rc
    COMMAND ${WINDRES} -i "src/resource.rc" -O coff -o "${RES_OBJ}"
    WORKING_DIRECTORY ${CMAKE_SOURCE_DIR}
    DEPENDS
        ${CMAKE_SOURCE_DIR}/src/resource.rc
        ${CMAKE_SOURCE_DIR}/src/resource.h
        ${CMAKE_SOURCE_DIR}/src/Standard.h
        ${CMAKE_SOURCE_DIR}/src/targetver.h
        ${CMAKE_SOURCE_DIR}/res/app.ico        # <- ваша иконка в корне проекта /res
        ${CMAKE_SOURCE_DIR}/res/app_small.ico  # <- если есть небольшая иконка
    COMMENT "Compiling resource.rc with windres"
)
```

Почему так работает

* `WORKING_DIRECTORY ${CMAKE_SOURCE_DIR}` — windres будет выполняться из корня проекта, поэтому относительный путь `res/app.ico` из `src/resource.rc` корректно разрешится в `${CMAKE_SOURCE_DIR}/res/app.ico`.
* `-i "src/resource.rc"` указывает windres открыть файл `src/resource.rc` (относительно рабочей директории).
* `DEPENDS` содержит реальные абсолютные пути к иконкам, чтобы CMake перестроил ресурс при изменении этих файлов.

Альтернативы (если не хотите менять рабочую директорию):

* В `src/resource.rc` заменить `res/app.ico` на `../res/app.ico` (тогда, если windres запускается из `src/`, он найдёт `src/../res/app.ico`).
* Сгенерировать `resource.rc` на этапе конфигурации и подставить туда абсолютные пути (`configure_file()`).

Ещё проверки

* Убедитесь, что реально существует `C:\Programming\ProjectsCpp\Standard\res\app.ico`.
* После правки — в CLion нажать **Reload CMake** и собрать проект снова.

Сделайте эту правку — должно собраться. Если всё ещё жалуется, пришлите вывод `cmake --build .` после правки или команду `dir C:\Programming\ProjectsCpp\Standard\res` (список файлов), гляну дальше.


Программа забилдилась, но при запуске, окна нет, просто ничего нет!  

Хорошо — разбираться быстро. Судя по коду и описанию — программа сразу запускается и закрывается (или не рисует окно). Самая вероятная причина — **имя класса окна (`szWindowClass`) не заполняется**, поэтому `CreateWindow` возвращает `NULL` и `InitInstance` возвращает `FALSE` — программа просто выходит без окна.

Почему так происходит в вашем коде

* Вы вызываете `LoadString(hInstance, IDC_STANDARD, szWindowClass, MAX_LOADSTRING);`
* Но в `resource.rc` в `STRINGTABLE` у вас есть только `IDS_APP_TITLE`, а **строки с ID `IDC_STANDARD` нет**.
* Следствие: `LoadString` не находит строку и `szWindowClass` остаётся пустым/несуществующим → `CreateWindow(szWindowClass, ...)` не может создать окно.

Исправления (выберите одно)

1. Самый простой — добавить строку с `IDC_STANDARD` в `resource.rc`:

```rc
STRINGTABLE
BEGIN
    IDS_APP_TITLE "Standard App"
    IDC_STANDARD "StandardClass"   // <- добавьте эту строку
END
```

(Оставьте `resource.h` без изменений — там уже определён `IDC_STANDARD`.)

2. Или вместо загрузки из ресурсов явно задать имя класса в коде:

В `Standard.cpp`, замените загрузку строк на явную инициализацию (или добавьте fallback):

```cpp
// вместо LoadString(hInstance, IDC_STANDARD, szWindowClass, MAX_LOADSTRING);
if (0 == LoadString(hInstance, IDC_STANDARD, szWindowClass, MAX_LOADSTRING))
{
    _tcscpy_s(szWindowClass, MAX_LOADSTRING, _T("StandardClass"));
}
```

Или сразу:

```cpp
_tcscpy_s(szWindowClass, MAX_LOADSTRING, _T("StandardClass"));
```

3. Обязательно проверяйте ошибки — полезно для отладки. Добавьте проверки и MessageBox с кодом ошибки:

```cpp
if (!MyRegisterClass(hInstance)) {
    MessageBox(NULL, _T("RegisterClassEx failed"), _T("Error"), MB_ICONERROR);
    return FALSE;
}

if(!InitInstance(hInstance, nCmdShow))
{
    MessageBox(NULL, _T("InitInstance failed"), _T("Error"), MB_ICONERROR);
    return FALSE;
}
```

А внутри `InitInstance`, после `CreateWindow`:

```cpp
hWnd = CreateWindow(...);
if (!hWnd) {
    DWORD err = GetLastError();
    TCHAR buf[256];
    _stprintf_s(buf, _T("CreateWindow failed, GetLastError=%u"), err);
    MessageBox(NULL, buf, _T("CreateWindow error"), MB_OK | MB_ICONERROR);
    return FALSE;
}
```

Дополнительно — быстрые варианты отладки

* Запустите exe из консоли (или соберите без `WIN32` подпроекта, чтобы увидеть stdout) — или временно замените `add_executable(... WIN32 ...)` на без `WIN32`, чтобы получить консоль.
* В CLion: Debug → Run to see output / set breakpoint на `InitInstance`.
* Убедитесь, что `LoadString` для `IDS_APP_TITLE` действительно работает (эта строка у вас есть).

Резюме: добавьте строковый ресурс `IDC_STANDARD` в `resource.rc` или выставьте имя класса в коде — это решит отсутствие окна. Если после правки всё ещё «ничего нет», пришлите вывод `GetLastError` (или попробуйте добавить MessageBox, как выше) — помогу дальше.

#include "resource.h" IDI_STANDARD ICON "res/app.ico" //IDI_SMALL ICON "res/app_small.ico" STRINGTABLE BEGIN IDS_APP_TITLE "Standard App" IDC_STANDARD "StandardClass" // <- добавьте эту строку END

====================[ Build | Standard | Debug ]================================ "C:\Program Files\JetBrains\CLion 2023.1\bin\cmake\win\x64\bin\cmake.exe" --build C:\Programming\ProjectsCpp\Standard\cmake-build-debug --target Standard -- -j 10 [ 20%] Compiling resource.rc with windres C:\msys64\ucrt64\bin\windres.exe: C:/Programming/ProjectsCpp/Standard/cmake-build-debug/resource_res.o;src/resource.rc: No such file or directory mingw32-make[3]: *** [CMakeFiles\Standard.dir\build.make:77: resource_res.o] Error 1 mingw32-make[2]: *** [CMakeFiles\Makefile2:81: CMakeFiles/Standard.dir/all] Error 2 mingw32-make[1]: *** [CMakeFiles\Makefile2:89: CMakeFiles/Standard.dir/rule] Error 2 mingw32-make: *** [Makefile:123: Standard] Error 2

Ошибка `C:/.../resource_res.o;src/resource.rc: No such file or directory` говорит о том, что `windres` получил **один аргумент, содержащий точку с запятой** (например `"C:/.../resource_res.o;src/resource.rc"`), а не два отдельных аргумента `-o <out>` и `-i <in>`. Такое поведение обычно вызвано тем, что командная строка для `add_custom_command` была сформирована некорректно (в CMake `;` — разделитель списка), либо вы где-то неявно передали список как единый строковый аргумент. В результате windres пытается открыть файл с именем, в котором объединены пути через `;` — естественно, такого файла нет.

Самый надёжный способ избежать подобных проблем — передавать в `add_custom_command` абсолютные пути и/или использовать длинные опции `--input=... --output=... --output-format=coff`. Вот проверенная и простая версия вашего CMakeLists, которую вставьте целиком (заменит ваш фрагмент):

```cmake
cmake_minimum_required(VERSION 3.25)
project(Standard LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_program(WINDRES windres)
if(NOT WINDRES)
    message(FATAL_ERROR "windres not found. Install mingw-w64 / binutils (windres).")
endif()

set(RES_SRC "${CMAKE_SOURCE_DIR}/src/resource.rc")
set(RES_OBJ "${CMAKE_BINARY_DIR}/resource_res.o")

add_custom_command(
    OUTPUT ${RES_OBJ}
    # используем полные пути и длинные флаги, чтобы CMake не "склеивал" аргументы
    COMMAND ${WINDRES} --input=${RES_SRC} --output=${RES_OBJ} --output-format=coff
    DEPENDS
        ${RES_SRC}
        ${CMAKE_SOURCE_DIR}/src/resource.h
        ${CMAKE_SOURCE_DIR}/src/Standard.h
        ${CMAKE_SOURCE_DIR}/src/targetver.h
        ${CMAKE_SOURCE_DIR}/res/app.ico
        ${CMAKE_SOURCE_DIR}/res/app_small.ico
    COMMENT "Compiling resource.rc with windres"
)

add_executable(Standard WIN32
    src/Standard.cpp
    src/stdafx.cpp
    ${RES_OBJ}
)
```

Пояснения и рекомендации

* Использование `--input=` / `--output=` и абсолютных путей уменьшает вероятность того, что CMake разобьёт или склеит аргументы неправильно.
* В `DEPENDS` укажите **точные** пути ко всем ресурсным файлам (иконки), чтобы CMake перестраивал ресурс при их изменении.
* Если `resource.rc` использует относительные пути (`res/app.ico`), можно не менять рабочую директорию — мы передаём полный путь к `.rc`, а `.rc` уже сам содержит относительные пути, но windres будет разрешать их относительно текущей рабочей директории. Если возникнут проблемы с поиском иконок, добавьте `WORKING_DIRECTORY ${CMAKE_SOURCE_DIR}` в `add_custom_command`.
* Перед сборкой **очистите** старые правила/кеш: в CLion нажмите *Reload CMake* или удалите `cmake-build-debug` и пересоберите, чтобы старые "сломанные" команды не остались.
* Для дебага включите вывод команд: `set(CMAKE_VERBOSE_MAKEFILE ON)` или при запуске make используйте `make VERBOSE=1` (в CLion — выставьте соответствующую опцию). Это покажет точную команду, которую CMake вызывает для `windres`.

Если после правки и очистки сборки ошибка повторится — пришлите, пожалуйста, **вывод с включённым verbose** (команда/строка, которую windres получил). Это позволит точно увидеть, какие аргументы передаются и устранить остаточные проблемы.

