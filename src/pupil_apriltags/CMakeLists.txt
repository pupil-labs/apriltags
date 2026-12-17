project(apriltag-python-bindings)
cmake_minimum_required(VERSION 3.5)

set(CMAKE_JOB_POOL_COMPILE:STRING compile)
set(CMAKE_JOB_POOL_LINK:STRING link)
set(CMAKE_JOB_POOLS:STRING compile=5;link=2)

add_subdirectory(../../apriltags-source skbuild-lib)

# Backport AprilRobotics/apriltag@5ed87e7 until apriltags-source includes it.
# Patch only the build tree so wheel and sdist builds work without Git or patch.
set(quad_source "${CMAKE_CURRENT_SOURCE_DIR}/../../apriltags-source/apriltag_quad_thresh.c")
set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${quad_source}")
file(READ "${quad_source}" quad_code)
set(early_return "if (nmaxima < 4)\n        return 0;")
set(fixed_return [=[if (nmaxima < 4) {
        free(maxima);
        free(maxima_errs);
        return 0;
    }]=])
string(REPLACE "${early_return}" "${fixed_return}" patched_code "${quad_code}")
if(patched_code STREQUAL quad_code)
    message(FATAL_ERROR "Recheck the quad_segment_maxima backport against apriltags-source")
endif()

set(patched_source "${CMAKE_CURRENT_BINARY_DIR}/apriltag_quad_thresh.c")
file(WRITE "${patched_source}" "${patched_code}")
get_target_property(apriltag_sources apriltag SOURCES)
list(REMOVE_ITEM apriltag_sources apriltag_quad_thresh.c)
set_property(TARGET apriltag PROPERTY SOURCES ${apriltag_sources} "${patched_source}")
