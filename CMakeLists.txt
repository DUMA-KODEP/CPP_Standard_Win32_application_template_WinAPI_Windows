cmake_minimum_required(VERSION 3.25)
project(CPP_Standard_Win32_application_template_WinAPI_Windows LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_program(WINDRES windres)
if(NOT WINDRES)
    message(FATAL_ERROR "windres not found. Install mingw-w64 / binutils (windres).")
endif()

set(RES_SRC ${CMAKE_SOURCE_DIR}/src/resource.rc)
set(RES_OBJ ${CMAKE_BINARY_DIR}/resource_res.o)

set(RES_SRC ${CMAKE_SOURCE_DIR}/src/resource.rc)
set(RES_OBJ ${CMAKE_BINARY_DIR}/resource_res.o)

add_custom_command(
        OUTPUT ${RES_OBJ}
        # запускаем windres из корня проекта,
        # используем полные пути и длинные флаги, чтобы CMake не "склеивал" аргументы
        COMMAND ${WINDRES} --input=${RES_SRC} --output=${RES_OBJ} --output-format=coff

        WORKING_DIRECTORY ${CMAKE_SOURCE_DIR}
        DEPENDS
        ${CMAKE_SOURCE_DIR}/src/resource.rc
        ${CMAKE_SOURCE_DIR}/src/resource.h
        ${CMAKE_SOURCE_DIR}/src/Standard.h
        ${CMAKE_SOURCE_DIR}/src/targetver.h
        ${CMAKE_SOURCE_DIR}/res/app.ico        # <- ваша иконка в корне проекта /res
        # ${CMAKE_SOURCE_DIR}/res/app_small.ico  # <- если есть небольшая иконка
        COMMENT "Compiling resource.rc with windres"
)

add_executable(Standard WIN32
        src/Standard.cpp
        src/stdafx.cpp
        src/stdafx.h
        src/targetver.h
        ${RES_OBJ}
        )
