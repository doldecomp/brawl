#!/usr/bin/env python3

###
# Generates build files for the project.
# This file also includes the project configuration,
# such as compiler flags and the object matching status.
#
# Usage:
#   python3 configure.py
#   ninja
#
# Append --help to see available options.
###

import argparse
import sys
from pathlib import Path

from tools.project import (
    Object,
    ProgressCategory,
    ProjectConfig,
    calculate_progress,
    generate_build,
    is_windows,
)

# Game versions
DEFAULT_VERSION = 3  # RSBE01_02
VERSIONS = [
    "RSBJ01_00",  # Japan Rev 0 (January 31, 2008)
    "RSBJ01_01",  # Japan Rev 1 (?)
    "RSBE01_01",  # USA Rev 1 (March 9, 2008)
    "RSBE01_02",  # USA Rev 2 (?)
    "RSBP01_00",  # PAL Rev 0 (June 27, 2008)
    "RSBP01_01",  # PAL Rev 1 (?)
    "RSBK01_00",  # Korea Rev 0 (April 29, 2010)
]

parser = argparse.ArgumentParser()
parser.add_argument(
    "mode",
    choices=["configure", "progress"],
    default="configure",
    help="script mode (default: configure)",
    nargs="?",
)
parser.add_argument(
    "-v",
    "--version",
    choices=VERSIONS,
    type=str.upper,
    default=VERSIONS[DEFAULT_VERSION],
    help="version to build",
)
parser.add_argument(
    "--build-dir",
    metavar="DIR",
    type=Path,
    default=Path("build"),
    help="base build directory (default: build)",
)
parser.add_argument(
    "--binutils",
    metavar="BINARY",
    type=Path,
    help="path to binutils (optional)",
)
parser.add_argument(
    "--compilers",
    metavar="DIR",
    type=Path,
    help="path to compilers (optional)",
)
parser.add_argument(
    "--map",
    action="store_true",
    help="generate map file(s)",
)
parser.add_argument(
    "--debug",
    action="store_true",
    help="build with debug info (non-matching)",
)
if not is_windows():
    parser.add_argument(
        "--wrapper",
        metavar="BINARY",
        type=Path,
        help="path to wibo or wine (optional)",
    )
parser.add_argument(
    "--dtk",
    metavar="BINARY | DIR",
    type=Path,
    help="path to decomp-toolkit binary or source (optional)",
)
parser.add_argument(
    "--objdiff",
    metavar="BINARY | DIR",
    type=Path,
    help="path to objdiff-cli binary or source (optional)",
)
parser.add_argument(
    "--sjiswrap",
    metavar="EXE",
    type=Path,
    help="path to sjiswrap.exe (optional)",
)
parser.add_argument(
    "--verbose",
    action="store_true",
    help="print verbose output",
)
parser.add_argument(
    "--non-matching",
    dest="non_matching",
    action="store_true",
    help="builds equivalent (but non-matching) or modded objects",
)
parser.add_argument(
    "--no-progress",
    dest="progress",
    action="store_false",
    help="disable progress calculation",
)
args = parser.parse_args()

config = ProjectConfig()
config.version = str(args.version)
version_num = VERSIONS.index(config.version)

# Apply arguments
config.build_dir = args.build_dir
config.dtk_path = args.dtk
config.objdiff_path = args.objdiff
config.binutils_path = args.binutils
config.compilers_path = args.compilers
config.generate_map = args.map
config.non_matching = args.non_matching
config.sjiswrap_path = args.sjiswrap
config.progress = args.progress
if not is_windows():
    config.wrapper = args.wrapper
# Don't build asm unless we're --non-matching
if not config.non_matching:
    config.asm_dir = None

# Tool versions
config.binutils_tag = "2.42-1"
config.compilers_tag = "20250812"
config.dtk_tag = "v1.7.5"
config.objdiff_tag = "v3.4.4"
config.sjiswrap_tag = "v1.2.2"
config.wibo_tag = "1.0.0"

# Project
config.config_path = Path("config") / config.version / "config.yml"
config.check_sha_path = Path("config") / config.version / "build.sha1"
config.asflags = [
    "-mgekko",
    "--strip-local-absolute",
    "-I include",
    f"-I build/{config.version}/include",
    f"--defsym BUILD_VERSION={version_num}",
    f"--defsym VERSION_{config.version}",
]
config.ldflags = [
    "-fp hardware",
    "-nodefaults",
]
if args.debug:
    config.ldflags.append("-g")  # Or -gdwarf-2 for Wii linkers
if args.map:
    config.ldflags.append("-mapunused")
    # config.ldflags.append("-listclosure") # For Wii linkers

# Use for any additional files that should cause a re-configure when modified
config.reconfig_deps = []

# Optional numeric ID for decomp.me preset
# Can be overridden in libraries or objects
config.scratch_preset_id = None

# Base flags, common to most GC/Wii games.
# Generally leave untouched, with overrides added below.
cflags_base = [
    "-nodefaults",
    "-proc gekko",
    "-align powerpc",
    "-enum int",
    "-fp hardware",
    "-Cpp_exceptions off",
    # "-W all",
    "-O4,p",
    "-inline auto",
    '-pragma "cats off"',
    '-pragma "warn_notinlined off"',
    "-maxerrors 1",
    "-nosyspath",
    "-RTTI off",
    "-fp_contract off",
    "-str reuse",
    "-enc SJIS",
    "-i include",
    f"-i build/{config.version}/include",
    f"-DBUILD_VERSION={version_num}",
    f"-DVERSION_{config.version}",
]

cflags_common = [
    *cflags_base,
    "-DMATCHING",
    "-Iinclude",
    "-Iinclude/Brawl/Include",
    "-Iinclude/nw4r/include",
    "-Iinclude/OpenRVL/include",
    "-Iinclude/OpenRVL/include/MetroTRK",
    "-Iinclude/OpenRVL/include/revolution",
    "-Iinclude/OpenRVL/include/RVLFaceLib",
    "-Iinclude/OpenRVL/include/stl",
    "-Iinclude/utils/include",
    "-RTTI on",
    "-ipa file",
]

# Debug flags
if args.debug:
    # Or -sym dwarf-2 for Wii compilers
    cflags_base.extend(["-sym on", "-DDEBUG=1"])
else:
    cflags_base.append("-DNDEBUG=1")

# Metrowerks library flags
cflags_runtime = [
    *cflags_base,
    "-use_lmw_stmw on",
    "-str reuse,pool,readonly",
    "-gccinc",
    "-common off",
    "-inline auto",
]

# RVL SDK flags
cflags_rvl = [
    *cflags_base,
    "-ipa file",
    "-Iinclude/OpenRVL/include",
    "-Iinclude/OpenRVL/include/revolution",
    "-Iinclude/OpenRVL/include/stl",
]

# NW4R flags
cflags_nw4r = [
    *cflags_base,
    "-ipa file",
    "-Iinclude/nw4r/include",
    "-Iinclude/OpenRVL/include",
    "-Iinclude/OpenRVL/include/revolution",
    "-Iinclude/OpenRVL/include/stl",
]

# REL flags
config.rel_strip_partial = True
cflags_rel = [
    *cflags_common,
    "-fp_contract off",
    "-sdata 0",
    "-sdata2 0",
]

cflags_fighter = ["-O2,s" if flag == "-O4,p" else flag for flag in cflags_rel]
cflags_sora_enemy = ["-O2,s" if flag == "-O4,p" else flag for flag in cflags_rel]
cflags_st_starfox = [*cflags_rel, "-inline on,noauto"]

config.linker_version = "GC/3.0a5.2"

Matching = True  # Object matches and should be linked
NonMatching = False  # Object does not match and should not be linked
Equivalent = (
    config.non_matching
)  # Object should be linked when configured with --non-matching


# Object is only matching for specific versions
def MatchingFor(*versions):
    return config.version in versions


# RVL SDK module of an object path (revolution/<module>/..., or RVLFaceLib/... for RFL)
def rvl_module(name):
    root, module = name.split("/")[:2]
    return "RFL" if root == "RVLFaceLib" else module


# RVL SDK object, tracked under "rvl" and its module
def RVLObject(completed, name, **options):
    module = rvl_module(name)
    return Object(
        completed, name, progress_category=["rvl", f"rvl_{module}"], **options
    )


# NW4R object (nw4r/<module>/...), tracked under "nw4r" and its module
def NW4RObject(completed, name, **options):
    module = name.split("/")[1]
    return Object(
        completed, name, progress_category=["nw4r", f"nw4r_{module}"], **options
    )


config.warn_missing_config = True
config.warn_missing_source = False
config.libs = [
    {
        "lib": "Runtime.PPCEABI.H",
        "mw_version": config.linker_version,
        "cflags": cflags_runtime,
        "host": False,
        "objects": [
            Object(NonMatching, "Runtime.PPCEABI.H/global_destructor_chain.c"),
            Object(NonMatching, "Runtime.PPCEABI.H/__init_cpp_exceptions.cpp"),
        ],
    },
    {
        "lib": "RVL_SDK",
        "mw_version": config.linker_version,
        "cflags": cflags_rvl,
        "host": False,
        "objects": [
            RVLObject(Matching, "revolution/BASE/PPCArch.c"),

            RVLObject(Matching, "revolution/OS/OS.c"),
            RVLObject(Matching, "revolution/OS/OSAlarm.c"),
            RVLObject(Matching, "revolution/OS/OSAlloc.c"),
            RVLObject(Matching, "revolution/OS/OSArena.c"),
            RVLObject(Matching, "revolution/OS/OSAudioSystem.c"),
            RVLObject(Matching, "revolution/OS/OSCache.c"),
            RVLObject(Matching, "revolution/OS/OSContext.c"),
            RVLObject(Matching, "revolution/OS/OSError.c"),
            RVLObject(Matching, "revolution/OS/OSExec.c"),
            RVLObject(Matching, "revolution/OS/OSFatal.c"),
            RVLObject(Matching, "revolution/OS/OSFont.c"),
            RVLObject(Matching, "revolution/OS/OSInterrupt.c"),
            RVLObject(Matching, "revolution/OS/OSLink.c"),
            RVLObject(Matching, "revolution/OS/OSMessage.c"),
            RVLObject(Matching, "revolution/OS/OSMemory.c"),
            RVLObject(Matching, "revolution/OS/OSMutex.c"),
            RVLObject(Matching, "revolution/OS/OSReboot.c"),
            RVLObject(Matching, "revolution/OS/OSReset.c"),
            RVLObject(Matching, "revolution/OS/OSRtc.c"),
            RVLObject(Matching, "revolution/OS/OSSemaphore.c"),
            RVLObject(Matching, "revolution/OS/OSSync.c"),
            RVLObject(Matching, "revolution/OS/OSThread.c"),
            RVLObject(Matching, "revolution/OS/OSTime.c"),
            RVLObject(Matching, "revolution/OS/OSUtf.c"),
            RVLObject(Matching, "revolution/OS/OSIpc.c"),
            RVLObject(Matching, "revolution/OS/OSStateTM.c"),
            RVLObject(Matching, "revolution/OS/OSPlayRecord.c"),
            RVLObject(Matching, "revolution/OS/OSStateFlags.c"),
            RVLObject(Matching, "revolution/OS/OSNet.c"),
            RVLObject(Matching, "revolution/OS/OSNandbootInfo.c"),
            RVLObject(Matching, "revolution/OS/OSPlayTime.c"),
            RVLObject(Matching, "revolution/OS/__ppc_eabi_init.c"),

            RVLObject(NonMatching, "revolution/EXI/EXIBios.c"),
            RVLObject(NonMatching, "revolution/EXI/EXIUart.c"),
            RVLObject(NonMatching, "revolution/EXI/EXICommon.c"),

            RVLObject(NonMatching, "revolution/SI/SIBios.c"),
            RVLObject(NonMatching, "revolution/SI/SISamplingRate.c"),

            RVLObject(NonMatching, "revolution/DB/db.c"),

            RVLObject(NonMatching, "revolution/VI/vi.c"),
            RVLObject(NonMatching, "revolution/VI/i2c.c"),
            RVLObject(NonMatching, "revolution/VI/vi3in1.c"),

            RVLObject(Matching, "revolution/MTX/mtx.c"),
            RVLObject(Matching, "revolution/MTX/mtxvec.c"),
            RVLObject(Matching, "revolution/MTX/mtx44.c"),
            RVLObject(Matching, "revolution/MTX/vec.c"),
            RVLObject(Matching, "revolution/MTX/quat.c"),

            RVLObject(NonMatching, "revolution/GX/GXInit.c"),
            RVLObject(NonMatching, "revolution/GX/GXFifo.c"),
            RVLObject(Matching, "revolution/GX/GXAttr.c"),
            RVLObject(NonMatching, "revolution/GX/GXMisc.c"),
            RVLObject(NonMatching, "revolution/GX/GXGeometry.c"),
            RVLObject(NonMatching, "revolution/GX/GXFrameBuf.c"),
            RVLObject(NonMatching, "revolution/GX/GXLight.c"),
            RVLObject(NonMatching, "revolution/GX/GXTexture.c"),
            RVLObject(Matching, "revolution/GX/GXBump.c"),
            RVLObject(NonMatching, "revolution/GX/GXTev.c"),
            RVLObject(NonMatching, "revolution/GX/GXPixel.c"),
            RVLObject(Matching, "revolution/GX/GXDraw.c"),
            RVLObject(Matching, "revolution/GX/GXDisplayList.c"),
            RVLObject(NonMatching, "revolution/GX/GXTransform.c"),
            RVLObject(NonMatching, "revolution/GX/GXPerf.c"),

            RVLObject(NonMatching, "revolution/DVD/dvdfs.c"),
            RVLObject(NonMatching, "revolution/DVD/dvd.c"),
            RVLObject(NonMatching, "revolution/DVD/dvdqueue.c"),
            RVLObject(NonMatching, "revolution/DVD/dvderror.c"),
            RVLObject(NonMatching, "revolution/DVD/dvdidutils.c"),
            RVLObject(NonMatching, "revolution/DVD/dvdFatal.c"),
            RVLObject(NonMatching, "revolution/DVD/dvdDeviceError.c"),
            RVLObject(NonMatching, "revolution/DVD/dvd_broadway.c"),

            RVLObject(NonMatching, "revolution/AI/ai.c"),

            RVLObject(NonMatching, "revolution/AX/AX.c"),
            RVLObject(NonMatching, "revolution/AX/AXAlloc.c"),
            RVLObject(NonMatching, "revolution/AX/AXAux.c"),
            RVLObject(NonMatching, "revolution/AX/AXCL.c"),
            RVLObject(NonMatching, "revolution/AX/AXOut.c"),
            RVLObject(NonMatching, "revolution/AX/AXSPB.c"),
            RVLObject(NonMatching, "revolution/AX/AXVPB.c"),
            RVLObject(NonMatching, "revolution/AX/AXProf.c"),

            RVLObject(NonMatching, "revolution/AXFX/AXFXReverbHi.c"),
            RVLObject(NonMatching, "revolution/AXFX/AXFXReverbHiExp.c"),
            RVLObject(NonMatching, "revolution/AXFX/AXFXDelay.c"),
            RVLObject(NonMatching, "revolution/AXFX/AXFXHooks.c"),

            RVLObject(NonMatching, "revolution/MEM/mem_heapCommon.c"),
            RVLObject(NonMatching, "revolution/MEM/mem_expHeap.c"),
            RVLObject(NonMatching, "revolution/MEM/mem_frameHeap.c"),
            RVLObject(NonMatching, "revolution/MEM/mem_allocator.c"),
            RVLObject(NonMatching, "revolution/MEM/mem_list.c"),

            RVLObject(NonMatching, "revolution/CX/CX_unsplit.o"),

            RVLObject(NonMatching, "revolution/MIX/MIX_unsplit.o"),

            RVLObject(NonMatching, "revolution/DSP/dsp.c"),
            RVLObject(NonMatching, "revolution/DSP/dsp_debug.c"),
            RVLObject(NonMatching, "revolution/DSP/dsp_task.c"),

            RVLObject(NonMatching, "revolution/CARD/CARD_unsplit.o"),

            RVLObject(NonMatching, "revolution/NAND/nand.c"),
            RVLObject(NonMatching, "revolution/NAND/NANDOpenClose.c"),
            RVLObject(NonMatching, "revolution/NAND/NANDCore.c"),
            RVLObject(NonMatching, "revolution/NAND/NANDCheck.c"),
            RVLObject(NonMatching, "revolution/NAND/NANDLogging.c"),

            RVLObject(NonMatching, "revolution/SC/scsystem.c"),
            RVLObject(NonMatching, "revolution/SC/scapi.c"),
            RVLObject(NonMatching, "revolution/SC/scapi_prdinfo.c"),

            RVLObject(Matching, "revolution/WENC/wenc.c"),

            RVLObject(NonMatching, "revolution/ARC/arc.c"),

            RVLObject(NonMatching, "revolution/ESP/esp.c"),

            RVLObject(NonMatching, "revolution/IPC/ipcMain.c"),
            RVLObject(NonMatching, "revolution/IPC/ipcclt.c"),
            RVLObject(NonMatching, "revolution/IPC/memory.c"),
            RVLObject(NonMatching, "revolution/IPC/ipcProfile.c"),

            RVLObject(NonMatching, "revolution/FS/fs.c"),

            RVLObject(NonMatching, "revolution/PAD/Pad.c"),

            RVLObject(NonMatching, "revolution/WPAD/WPAD.c"),
            RVLObject(NonMatching, "revolution/WPAD/WPADHIDParser.c"),
            RVLObject(NonMatching, "revolution/WPAD/WPADEncrypt.c"),
            RVLObject(NonMatching, "revolution/WPAD/WPADMem.c"),
            RVLObject(NonMatching, "revolution/WPAD/debug_msg.c"),

            RVLObject(NonMatching, "revolution/KPAD/KPAD.c"),

            RVLObject(NonMatching, "revolution/EUART/euart.c"),

            RVLObject(NonMatching, "revolution/USB/usb.c"),

            RVLObject(NonMatching, "revolution/WUD/WUD.c"),
            RVLObject(NonMatching, "revolution/WUD/WUDHidHost.c"),
            RVLObject(NonMatching, "revolution/WUD/debug_msg.c"),

            RVLObject(NonMatching, "revolution/BTE/gki_buffer.c"),
            RVLObject(NonMatching, "revolution/BTE/gki_time.c"),
            RVLObject(NonMatching, "revolution/BTE/gki_ppc.c"),
            RVLObject(NonMatching, "revolution/BTE/hcisu_h2.c"),
            RVLObject(NonMatching, "revolution/BTE/uusb_ppc.c"),
            RVLObject(NonMatching, "revolution/BTE/bte_hcisu.c"),
            RVLObject(NonMatching, "revolution/BTE/bte_init.c"),
            RVLObject(NonMatching, "revolution/BTE/bte_logmsg.c"),
            RVLObject(NonMatching, "revolution/BTE/bte_main.c"),
            RVLObject(NonMatching, "revolution/BTE/btu_task1.c"),
            RVLObject(NonMatching, "revolution/BTE/bd.c"),
            RVLObject(NonMatching, "revolution/BTE/bta_sys_conn.c"),
            RVLObject(NonMatching, "revolution/BTE/bta_sys_main.c"),
            RVLObject(NonMatching, "revolution/BTE/ptim.c"),
            RVLObject(NonMatching, "revolution/BTE/utl.c"),
            RVLObject(NonMatching, "revolution/BTE/bta_dm_act.c"),
            RVLObject(NonMatching, "revolution/BTE/bta_dm_api.c"),
            RVLObject(NonMatching, "revolution/BTE/bta_dm_main.c"),
            RVLObject(NonMatching, "revolution/BTE/bta_dm_pm.c"),
            RVLObject(NonMatching, "revolution/BTE/bta_hh_act.c"),
            RVLObject(NonMatching, "revolution/BTE/bta_hh_api.c"),
            RVLObject(NonMatching, "revolution/BTE/bta_hh_main.c"),
            RVLObject(NonMatching, "revolution/BTE/bta_hh_utils.c"),
            RVLObject(NonMatching, "revolution/BTE/btm_acl.c"),
            RVLObject(NonMatching, "revolution/BTE/btm_dev.c"),
            RVLObject(NonMatching, "revolution/BTE/btm_devctl.c"),
            RVLObject(NonMatching, "revolution/BTE/btm_discovery.c"),
            RVLObject(NonMatching, "revolution/BTE/btm_inq.c"),
            RVLObject(NonMatching, "revolution/BTE/btm_main.c"),
            RVLObject(NonMatching, "revolution/BTE/btm_pm.c"),
            RVLObject(NonMatching, "revolution/BTE/btm_sco.c"),
            RVLObject(NonMatching, "revolution/BTE/btm_sec.c"),
            RVLObject(NonMatching, "revolution/BTE/btu_hcif.c"),
            RVLObject(NonMatching, "revolution/BTE/btu_init.c"),
            RVLObject(NonMatching, "revolution/BTE/wbt_ext.c"),
            RVLObject(NonMatching, "revolution/BTE/gap_api.c"),
            RVLObject(NonMatching, "revolution/BTE/gap_conn.c"),
            RVLObject(NonMatching, "revolution/BTE/gap_utils.c"),
            RVLObject(NonMatching, "revolution/BTE/hcicmds.c"),
            RVLObject(NonMatching, "revolution/BTE/hidd_api.c"),
            RVLObject(NonMatching, "revolution/BTE/hidd_conn.c"),
            RVLObject(NonMatching, "revolution/BTE/hidd_mgmt.c"),
            RVLObject(NonMatching, "revolution/BTE/hidd_pm.c"),
            RVLObject(NonMatching, "revolution/BTE/hidh_api.c"),
            RVLObject(NonMatching, "revolution/BTE/hidh_conn.c"),
            RVLObject(NonMatching, "revolution/BTE/l2c_api.c"),
            RVLObject(NonMatching, "revolution/BTE/l2c_csm.c"),
            RVLObject(NonMatching, "revolution/BTE/l2c_link.c"),
            RVLObject(NonMatching, "revolution/BTE/l2c_main.c"),
            RVLObject(NonMatching, "revolution/BTE/l2c_utils.c"),
            RVLObject(NonMatching, "revolution/BTE/port_api.c"),
            RVLObject(NonMatching, "revolution/BTE/port_rfc.c"),
            RVLObject(NonMatching, "revolution/BTE/port_utils.c"),
            RVLObject(NonMatching, "revolution/BTE/rfc_l2cap_if.c"),
            RVLObject(NonMatching, "revolution/BTE/rfc_mx_fsm.c"),
            RVLObject(NonMatching, "revolution/BTE/rfc_port_fsm.c"),
            RVLObject(NonMatching, "revolution/BTE/rfc_port_if.c"),
            RVLObject(NonMatching, "revolution/BTE/rfc_ts_frames.c"),
            RVLObject(NonMatching, "revolution/BTE/rfc_utils.c"),
            RVLObject(NonMatching, "revolution/BTE/sdp_api.c"),
            RVLObject(NonMatching, "revolution/BTE/sdp_db.c"),
            RVLObject(NonMatching, "revolution/BTE/sdp_discovery.c"),
            RVLObject(NonMatching, "revolution/BTE/sdp_main.c"),
            RVLObject(NonMatching, "revolution/BTE/sdp_server.c"),
            RVLObject(NonMatching, "revolution/BTE/sdp_utils.c"),

            RVLObject(NonMatching, "revolution/TPL/TPL.c"),

            RVLObject(NonMatching, "revolution/THP/THPDec.c"),
            RVLObject(NonMatching, "revolution/THP/THPAudio.c"),

            RVLObject(NonMatching, "revolution/NdevExi2AD/DebuggerDriver.c"),
            RVLObject(NonMatching, "revolution/NdevExi2AD/exi2.c"),

            RVLObject(NonMatching, "revolution/TMCC_JPEG/TMCC_JPEG_unsplit.o"),

            RVLObject(NonMatching, "revolution/HBM/HBM_unsplit.o"),

            RVLObject(NonMatching, "revolution/DWC/DWC_unsplit.o"),

            RVLObject(NonMatching, "revolution/NCD/NCD_unsplit.o"),

            RVLObject(NonMatching, "revolution/NET/NET_unsplit.o"),

            RVLObject(NonMatching, "revolution/NHTTP/NHTTP_unsplit.o"),

            RVLObject(NonMatching, "revolution/NWC24/NWC24StdAPI.c"),
            RVLObject(NonMatching, "revolution/NWC24/NWC24FileAPI.c"),
            RVLObject(NonMatching, "revolution/NWC24/NWC24Config.c"),
            RVLObject(NonMatching, "revolution/NWC24/NWC24Utils.c"),
            RVLObject(NonMatching, "revolution/NWC24/NWC24Manage.c"),
            RVLObject(NonMatching, "revolution/NWC24/NWC24MsgObj.c"),
            RVLObject(NonMatching, "revolution/NWC24/NWC24MBoxCtrl.c"),
            RVLObject(NonMatching, "revolution/NWC24/NWC24Mime.c"),
            RVLObject(NonMatching, "revolution/NWC24/NWC24Parser.c"),
            RVLObject(NonMatching, "revolution/NWC24/NWC24MsgCommit.c"),
            RVLObject(NonMatching, "revolution/NWC24/NWC24Schedule.c"),
            RVLObject(NonMatching, "revolution/NWC24/NWC24DateParser.c"),
            RVLObject(NonMatching, "revolution/NWC24/NWC24FriendList.c"),
            RVLObject(NonMatching, "revolution/NWC24/NWC24SecretFList.c"),
            RVLObject(NonMatching, "revolution/NWC24/NWC24UserId.c"),
            RVLObject(NonMatching, "revolution/NWC24/NWC24Time.c"),
            RVLObject(NonMatching, "revolution/NWC24/NWC24Ipc.c"),
            RVLObject(NonMatching, "revolution/NWC24/NWC24Download.c"),
            RVLObject(NonMatching, "revolution/NWC24/NWC24System.c"),

            RVLObject(NonMatching, "revolution/SO/SO_unsplit.o"),

            RVLObject(NonMatching, "revolution/SSL/SSL_unsplit.o"),

            RVLObject(NonMatching, "revolution/VF/pf_clib.c"),
            RVLObject(NonMatching, "revolution/VF/pf_code.c"),
            RVLObject(NonMatching, "revolution/VF/pf_service.c"),
            RVLObject(NonMatching, "revolution/VF/pf_str.c"),
            RVLObject(NonMatching, "revolution/VF/pf_w_clib.c"),
            RVLObject(NonMatching, "revolution/VF/pf_driver.c"),
            RVLObject(NonMatching, "revolution/VF/pdm_bpb.c"),
            RVLObject(NonMatching, "revolution/VF/pdm_disk.c"),
            RVLObject(NonMatching, "revolution/VF/pdm_partition.c"),
            RVLObject(NonMatching, "revolution/VF/pdm_mbr.c"),
            RVLObject(NonMatching, "revolution/VF/pdm_dskmng.c"),
            RVLObject(NonMatching, "revolution/VF/pf_cache.c"),
            RVLObject(NonMatching, "revolution/VF/pf_cluster.c"),
            RVLObject(NonMatching, "revolution/VF/pf_dir.c"),
            RVLObject(NonMatching, "revolution/VF/pf_entry.c"),
            RVLObject(NonMatching, "revolution/VF/pf_entry_iterator.c"),
            RVLObject(NonMatching, "revolution/VF/pf_fat.c"),
            RVLObject(NonMatching, "revolution/VF/pf_fat12.c"),
            RVLObject(NonMatching, "revolution/VF/pf_fat16.c"),
            RVLObject(NonMatching, "revolution/VF/pf_fat32.c"),
            RVLObject(NonMatching, "revolution/VF/pf_fatfs.c"),
            RVLObject(NonMatching, "revolution/VF/pf_file.c"),
            RVLObject(NonMatching, "revolution/VF/pf_path.c"),
            RVLObject(NonMatching, "revolution/VF/pf_sector.c"),
            RVLObject(NonMatching, "revolution/VF/pf_volume.c"),
            RVLObject(NonMatching, "revolution/VF/pf_cp932.c"),
            RVLObject(NonMatching, "revolution/VF/pf_api_util.c"),
            RVLObject(NonMatching, "revolution/VF/pf_attach.c"),
            RVLObject(NonMatching, "revolution/VF/pf_chdir.c"),
            RVLObject(NonMatching, "revolution/VF/pf_create.c"),
            RVLObject(NonMatching, "revolution/VF/pf_detach.c"),
            RVLObject(NonMatching, "revolution/VF/pf_errnum.c"),
            RVLObject(NonMatching, "revolution/VF/pf_fclose.c"),
            RVLObject(NonMatching, "revolution/VF/pf_finfo.c"),
            RVLObject(NonMatching, "revolution/VF/pf_fopen.c"),
            RVLObject(NonMatching, "revolution/VF/pf_format.c"),
            RVLObject(NonMatching, "revolution/VF/pf_fread.c"),
            RVLObject(NonMatching, "revolution/VF/pf_fseek.c"),
            RVLObject(NonMatching, "revolution/VF/pf_fsfirst.c"),
            RVLObject(NonMatching, "revolution/VF/pf_fsnext.c"),
            RVLObject(NonMatching, "revolution/VF/pf_fstat.c"),
            RVLObject(NonMatching, "revolution/VF/pf_fwrite.c"),
            RVLObject(NonMatching, "revolution/VF/pf_getdev.c"),
            RVLObject(NonMatching, "revolution/VF/pf_init_prfile2.c"),
            RVLObject(NonMatching, "revolution/VF/pf_mkdir.c"),
            RVLObject(NonMatching, "revolution/VF/pf_remove.c"),
            RVLObject(NonMatching, "revolution/VF/pf_unmount.c"),
            RVLObject(NonMatching, "revolution/VF/pf_filelock.c"),
            RVLObject(NonMatching, "revolution/VF/pf_system.c"),
            RVLObject(NonMatching, "revolution/VF/d_vf.c"),
            RVLObject(NonMatching, "revolution/VF/d_vf_sys.c"),
            RVLObject(NonMatching, "revolution/VF/d_hash.c"),
            RVLObject(NonMatching, "revolution/VF/d_time.c"),
            RVLObject(NonMatching, "revolution/VF/d_common.c"),
            RVLObject(NonMatching, "revolution/VF/nand_drv.c"),
            RVLObject(NonMatching, "revolution/VF/sd_drv.c"),

            RVLObject(NonMatching, "RVLFaceLib/RFL_System.c"),
            RVLObject(NonMatching, "RVLFaceLib/RFL_NANDLoader.c"),
            RVLObject(NonMatching, "RVLFaceLib/RFL_NANDAccess.c"),
            RVLObject(NonMatching, "RVLFaceLib/RFL_Model.c"),
            RVLObject(NonMatching, "RVLFaceLib/RFL_MakeTex.c"),
            RVLObject(NonMatching, "RVLFaceLib/RFL_HiddenDatabase.c"),
            RVLObject(NonMatching, "RVLFaceLib/RFL_Database.c"),
            RVLObject(NonMatching, "RVLFaceLib/RFL_Controller.c"),
            RVLObject(NonMatching, "RVLFaceLib/RFL_MiddleDatabase.c"),
            RVLObject(NonMatching, "RVLFaceLib/RFL_DefaultDatabase.c"),
            RVLObject(NonMatching, "RVLFaceLib/RFL_DataUtility.c"),
            RVLObject(NonMatching, "RVLFaceLib/RFL_Format.c"),
        ],
    },
    {
        "lib": "NW4R",
        "mw_version": config.linker_version,
        "cflags": cflags_nw4r,
        "host": False,
        "objects": [
            NW4RObject(NonMatching, "nw4r/ut/ut_list.cpp"),
            NW4RObject(NonMatching, "nw4r/ut/ut_LinkList.cpp"),
            NW4RObject(NonMatching, "nw4r/ut/ut_binaryFileFormat.cpp"),
            NW4RObject(NonMatching, "nw4r/ut/ut_CharStrmReader.cpp"),
            NW4RObject(NonMatching, "nw4r/ut/ut_TagProcessorBase.cpp"),
            NW4RObject(NonMatching, "nw4r/ut/ut_IOStream.cpp"),
            NW4RObject(NonMatching, "nw4r/ut/ut_FileStream.cpp"),
            NW4RObject(NonMatching, "nw4r/ut/ut_DvdFileStream.cpp"),
            NW4RObject(NonMatching, "nw4r/ut/ut_DvdLockedFileStream.cpp"),
            NW4RObject(NonMatching, "nw4r/ut/ut_LockedCache.cpp"),
            NW4RObject(NonMatching, "nw4r/ut/ut_Font.cpp"),
            NW4RObject(NonMatching, "nw4r/ut/ut_RomFont.cpp"),
            NW4RObject(NonMatching, "nw4r/ut/ut_ResFontBase.cpp"),
            NW4RObject(NonMatching, "nw4r/ut/ut_ResFont.cpp"),
            NW4RObject(NonMatching, "nw4r/ut/ut_CharWriter.cpp"),
            NW4RObject(NonMatching, "nw4r/ut/ut_TextWriterBase.cpp"),
            NW4RObject(NonMatching, "nw4r/math/math_arithmetic.cpp"),
            NW4RObject(NonMatching, "nw4r/math/math_triangular.cpp"),
            NW4RObject(NonMatching, "nw4r/math/math_types.cpp"),
            NW4RObject(NonMatching, "nw4r/math/math_geometry.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/ef_draworder.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/ef_effect.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/ef_effectsystem.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/ef_emitter.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/ef_animcurve.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/ef_particle.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/ef_particlemanager.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/ef_resource.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/ef_util.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/ef_handle.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/ef_emitterform.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/ef_creationqueue.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/emform/ef_emform.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/emform/ef_point.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/emform/ef_line.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/emform/ef_disc.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/emform/ef_sphere.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/emform/ef_cylinder.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/emform/ef_torus.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/emform/ef_cube.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/drawstrategy/ef_drawstrategybuilder.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/drawstrategy/ef_drawstrategyimpl.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/drawstrategy/ef_drawbillboardstrategy.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/drawstrategy/ef_drawdirectionalstrategy.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/drawstrategy/ef_drawfreestrategy.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/drawstrategy/ef_drawlinestrategy.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/drawstrategy/ef_drawpointstrategy.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/drawstrategy/ef_drawstripestrategy.cpp"),
            NW4RObject(NonMatching, "nw4r/ef/drawstrategy/ef_drawsmoothstripestrategy.cpp"),
            NW4RObject(NonMatching, "nw4r/lyt/lyt_pane.cpp"),
            NW4RObject(NonMatching, "nw4r/lyt/lyt_group.cpp"),
            NW4RObject(NonMatching, "nw4r/lyt/lyt_layout.cpp"),
            NW4RObject(NonMatching, "nw4r/lyt/lyt_picture.cpp"),
            NW4RObject(NonMatching, "nw4r/lyt/lyt_textBox.cpp"),
            NW4RObject(NonMatching, "nw4r/lyt/lyt_window.cpp"),
            NW4RObject(NonMatching, "nw4r/lyt/lyt_bounding.cpp"),
            NW4RObject(NonMatching, "nw4r/lyt/lyt_material.cpp"),
            NW4RObject(NonMatching, "nw4r/lyt/lyt_texMap.cpp"),
            NW4RObject(NonMatching, "nw4r/lyt/lyt_drawInfo.cpp"),
            NW4RObject(NonMatching, "nw4r/lyt/lyt_animation.cpp"),
            NW4RObject(NonMatching, "nw4r/lyt/lyt_resourceAccessor.cpp"),
            NW4RObject(NonMatching, "nw4r/lyt/lyt_arcResourceAccessor.cpp"),
            NW4RObject(NonMatching, "nw4r/lyt/lyt_common.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/res/g3d_rescommon.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/res/g3d_resdict.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/res/g3d_resfile.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/res/g3d_resmdl.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/res/g3d_resshp.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/res/g3d_restev.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/res/g3d_resmat.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/res/g3d_resvtx.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/res/g3d_restex.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/res/g3d_resnode.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/res/g3d_resanm.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/res/g3d_resanmvis.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/res/g3d_resanmclr.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/res/g3d_resanmtexpat.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/res/g3d_resanmtexsrt.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/res/g3d_resanmchr.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/res/g3d_reslightset.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/res/g3d_resanmamblight.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/res/g3d_resanmlight.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/res/g3d_resanmfog.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/res/g3d_resanmcamera.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/res/g3d_resanmscn.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/res/g3d_resanmshp.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_anmvis.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_anmclr.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_anmtexpat.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_anmtexsrt.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_anmchr.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_anmshp.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_anmscn.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_obj.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_anmobj.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/platform/g3d_gpu.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/platform/g3d_cpu.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_state.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_draw1mat1shp.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_calcview.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_dcc.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_workmem.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_calcworld.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_draw.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_camera.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_basic.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_maya.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_xsi.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_3dsmax.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_scnobj.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_scnroot.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_scnmdlsmpl.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_scnmdl.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_calcmaterial.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_init.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_scnproc.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_fog.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_light.cpp"),
            NW4RObject(NonMatching, "nw4r/g3d/g3d_calcvtx.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_AxManager.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_AxVoice.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_AxVoiceManager.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_AxfxImpl.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_Bank.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_BankFile.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_BasicPlayer.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_BasicSound.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_Channel.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_DisposeCallbackManager.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_DvdSoundArchive.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_EnvGenerator.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_ExternalSoundPlayer.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_FrameHeap.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_FxDelay.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_FxReverbHi.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_InstancePool.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_Lfo.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_MemorySoundArchive.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_MidiSeqPlayer.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_MmlParser.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_MmlSeqTrack.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_MmlSeqTrackAllocator.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_NandSoundArchive.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_RemoteSpeaker.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_RemoteSpeakerManager.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_SeqFile.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_SeqPlayer.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_SeqSound.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_SeqSoundHandle.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_SeqTrack.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_Sound3DActor.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_Sound3DListener.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_Sound3DManager.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_SoundActor.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_SoundArchive.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_SoundArchiveFile.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_SoundArchiveLoader.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_SoundArchivePlayer.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_SoundHandle.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_SoundHeap.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_SoundPlayer.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_SoundStartable.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_SoundSystem.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_SoundThread.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_StrmChannel.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_StrmFile.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_StrmPlayer.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_StrmSound.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_Task.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_TaskManager.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_TaskThread.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_Voice.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_VoiceManager.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_Util.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_WaveFile.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_WaveSound.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_WsdFile.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_WsdPlayer.cpp"),
            NW4RObject(NonMatching, "nw4r/snd/snd_adpcm.cpp"),
        ],
    },
    # The DOL
    {
        "lib": "sora",
        "mw_version": config.linker_version,
        "cflags": cflags_common,
        "host": False,
        "objects": [
            Object(Matching, "sora/sr/sr_getappname.cpp"),
            Object(Matching, "sora/sr/sr_common.cpp"),
            Object(Matching, "sora/sr/sr_revision.cpp"),
            Object(Matching, "sora/main.cpp"),
            Object(Matching, "sora/gf/gf_3d_scene_event.cpp"),
            Object(Matching, "sora/gf/gf_3d_scene_light_resource.cpp"),
            Object(Matching, "sora/gf/gf_archive_load_thread.cpp"),
            Object(Matching, "sora/gf/gf_archive_file.cpp"),
            Object(Matching, "sora/gf/gf_archive_db.cpp"),
            Object(Matching, "sora/gf/gf_archive_manager.cpp"),
            Object(Matching, "sora/gf/gf_camera_controller.cpp"),
            Object(Matching, "sora/gf/gf_callback.cpp"),
            Object(Matching, "sora/gf/gf_decomp.cpp"),
            Object(Matching, "sora/gf/gf_error_manager.cpp"),
            Object(Matching, "sora/gf/gf_error_check.cpp"),
            Object(Matching, "sora/gf/gf_file_io_handle.cpp"),
            Object(Matching, "sora/gf/gf_file_io_request.cpp"),
            Object(Matching, "sora/gf/gf_gameframe_counter.cpp"),
            Object(Matching, "sora/gf/gf_keep_fb.cpp"),
            Object(Matching, "sora/gf/gf_memory_util.cpp"),
            Object(Matching, "sora/gf/gf_pad_queue.cpp"),
            Object(Matching, "sora/gf/gf_pad_thread.cpp", extra_cflags=["-RTTI off"]),
            Object(Matching, "sora/gf/gf_scene.cpp"),
            Object(Matching, "sora/gf/gf_task.cpp"),
            Object(Matching, "sora/gf/gf_task_scheduler.cpp"),
            Object(Matching, "sora/gf/gf_thread.cpp"),
            Object(Matching, "sora/gf/gf_shutdown_manager.cpp"),
            Object(Matching, "sora/gf/gf_slow_manager.cpp"),
            Object(Matching, "sora/gf/gf_system_callback.cpp"),
            Object(Matching, "sora/gf/gf_capture_util.cpp"),
            Object(Matching, "sora/gf/gf_monitor.cpp"),
            Object(Matching, "sora/gf/gf_resource_loader.cpp"),
            Object(Matching, "sora/mt/mt_common.cpp"),
            Object(Matching, "sora/mt/mt_vector.cpp"),
            Object(Matching, "sora/mt/mt_vector_old.cpp"),
            Object(Matching, "sora/mt/mt_matrix.cpp"),
            Object(Matching, "sora/mt/mt_quaternion.cpp"),
            Object(Matching, "sora/mt/mt_prng.cpp", extra_cflags=["-RTTI off"]),
            Object(Matching, "sora/mt/mt_trig.cpp"),
            Object(Matching, "sora/mt/mt_prng_log.cpp"),
            Object(Matching, "sora/st/module.cpp"),
            Object(Matching, "sora/ut/ut_nw.cpp"),
            Object(Matching, "sora/ut/ut_relocate.cpp"),
            Object(Matching, "sora/ut/ut_list.cpp"),
            Object(Matching, "sora/ip/ip_human.cpp"),
            Object(NonMatching, "sora/ip/ip_network_producer.cpp"),
            Object(Matching, "sora/ef/ef_screen_handle.cpp"),
            Object(Matching, "sora/ec/ec_trace_mgr.cpp"),
            Object(Matching, "sora/snd/snd_3d_generator.cpp"),
            Object(Matching, "sora/snd/snd_init_thread.cpp"),
            Object(Matching, "sora/mv/mv_THPAudioDecode.cpp"),
            Object(Matching, "sora/mv/mv_THPRead.cpp"),
            Object(Matching, "sora/cm/cm_controller_default.cpp", extra_cflags=["-RTTI off"]),
            Object(Matching, "sora/cm/cm_controller_menu_fixed.cpp"),
            Object(Matching, "sora/cm/cm_controller_melee_fixed.cpp"),
            Object(Matching, "sora/cm/cm_stage_param.cpp"),
            Object(NonMatching, "sora/ty/ty_fig_listmng.cpp"),
            Object(Matching, "sora/if/if_wifipr_task.cpp"),
            Object(Matching, "sora/if/if_adv_task.cpp"),
            Object(Matching, "sora/if/if_stgedit.cpp"),
            Object(Matching, "sora/gr/collision/gr_collision_shape.cpp"),
            Object(Matching, "sora/gr/collision/gr_collision_data.cpp"),
            Object(Matching, "sora/gr/collision/gr_collision_handle.cpp"),
            Object(Matching, "sora/gr/collision/gr_collision_shape_rhombus.cpp", extra_cflags=["-RTTI off"]),
            Object(Matching, "sora/gr/collision/gr_collision_shape_circle.cpp", extra_cflags=["-RTTI off"]),
            Object(Matching, "sora/gr/gr_path.cpp"),
            Object(Matching, "sora/ac/ac_cmd_interpreter.cpp"),
            Object(Matching, "sora/ac/ac_anim_cmd_impl.cpp"),
            Object(Matching, "sora/ac/ac_null.cpp"),
            Object(Matching, "sora/ft/ft_system.cpp"),
            Object(NonMatching, "sora/nt/nt_report.cpp", extra_cflags=["-RTTI off"]),
            Object(Matching, "sora/nt/nt_send.cpp", extra_cflags=["-RTTI off"]),
            Object(Matching, "sora/nt/nt_offline.cpp", extra_cflags=["-RTTI off"]),
            Object(Matching, "sora/nt/d_net_connect.cpp"),
            Object(Matching, "sora/nt/nt_etc_dwc.cpp", extra_cflags=["-RTTI off"]),
            Object(Matching, "sora/nt/nt_etc_so.cpp", extra_cflags=["-O0", "-opt peephole", "-opt schedule", "-RTTI off"]),
            Object(Matching, "sora/ad/ad_static_data.cpp"),
            Object(Matching, "sora/st/st_data_container.cpp"),
            Object(Matching, "sora/st/st_data_container_multi.cpp"),
            Object(Matching, "sora/st/st_data_container_magic.cpp"),
        ],
    },
    # Common REL units
    {
        "lib": "REL",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [
            Object(Matching, "mo_adv_menu/mo_adv_menu.cpp"),
            Object(Matching, "mo_fighter/mo_fighter.cpp"),
            Object(Matching, "mo_menu/mo_menu.cpp"),
            Object(Matching, "mo_stage/mo_stage.cpp"),
            Object(Matching, "global_destructor_chain.c"),
            Object(Matching, "home_button_icon.cpp"),
        ],
    },
    # The RELs
    {
        "lib": "ft_captain",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_dedede",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_diddy",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_donkey",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_falco",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_fox",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_gamewatch",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_ganon",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_iceclimber",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_ike",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_kirby",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_koopa",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_link",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_lucario",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_lucas",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_luigi",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_mario",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_marth",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [
            Object(NonMatching, "mo_fighter/ft_marth/ft_marth.cpp"),
            Object(NonMatching, "mo_fighter/ft_marth/ft_marth_status_uniq_process_special_s.cpp"),
            Object(NonMatching, "mo_fighter/ft_marth/ft_marth_status_uniq_process_special_hi.cpp"),
            Object(NonMatching, "mo_fighter/ft_marth/ft_marth_status_uniq_process_special_lw.cpp"),
            Object(NonMatching, "mo_fighter/ft_marth/ft_marth_status_uniq_process_special_final.cpp"),
            Object(NonMatching, "mo_fighter/ft_marth/if_marth_final.cpp"),
        ],
    },
    {
        "lib": "ft_metaknight",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_ness",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_peach",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_pikachu",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_pikmin",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_pit",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_poke",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_purin",
        "mw_version": config.linker_version,
        "cflags": cflags_fighter,
        "host": False,
        "objects": [
            Object(NonMatching, "mo_fighter/ft_purin/ft_purin.cpp"),
        ],
    },
    {
        "lib": "ft_robot",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_samus",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_snake",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_sonic",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_toonlink",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_wario",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_wolf",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_yoshi",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_zako",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "ft_zelda",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_adv_menu_difficulty",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_adv_menu_ending",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_adv_menu_game_over",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_adv_menu_name",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_adv_menu_result",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_adv_menu_save_load",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_adv_menu_save_point",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_adv_menu_seal",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_adv_menu_sel_char",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_adv_menu_sel_map",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_adv_menu_telop",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_adv_menu_visual",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_adv_stage",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [
            Object(Matching, "mo_adv_stage/gr_adventure_final.cpp"),
            Object(Matching, "mo_adv_stage/mo_adv_stage.cpp"),
        ],
    },
    {
        "lib": "sora_enemy",
        "mw_version": config.linker_version,
        "cflags": cflags_sora_enemy,
        "host": False,
        "objects": [
            Object(Matching, "mo_enemy/sora_enemy/em_manager.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/em_archive.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/em_info.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/em_create.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/resource/em_resource_module_impl.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/stop/em_stop_module_impl.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/em_extend_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/em_external_value_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/em_target_search_unit.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/wnem/wn_em_resource_module_impl.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/wnem/wn_em_heap_module_impl.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/boobas/em_boobas_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/siralamos/em_siralamos_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/roada/em_roada_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/killer/em_killer_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/popperam/em_popperam_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/pacci/em_pacci_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/jyakeel/em_jyakeel_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/aroaros/em_aroaros_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/cymal/em_cymal_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/deathpod/em_deathpod_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/dekakuribo/em_dekakuribo_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/bucyulus/em_bucyulus_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/botron/em_botron_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/gyraan/em_gyraan_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/mite/em_mite_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/prim/em_prim_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/cataguard/em_cataguard_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/wnem/wn_em_report.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/kuribo/em_kuribo_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/flows/em_flows_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/tautau/em_tautau_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/shelly/em_shelly_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/teckin/em_teckin_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/spar/em_spar_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/hammerbros/em_hammerbros_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/kokkon/em_kokkon_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/bombhead/em_bombhead_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/ngagog/em_ngagog_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/faulong/em_faulong_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/bitan/em_bitan_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/patapata/em_patapata_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/jdus/em_jdus_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/ghamgha/em_ghamgha_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/robobeam/em_robobeam_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/robodistance/em_robodistance_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/robohoming/em_robohoming_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/robopunch/em_robopunch_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/arman/em_arman_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/arman/wnem_proc_arman.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/galfire/em_galfire_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/bosspackun/em_bosspackun_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/ghamghabase/em_ghamghabase_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/galleom/em_galleom_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/ridley/em_ridley_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/rayquaza/em_rayquaza_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/rayquaza/wnem_proc_rayquaza.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/duon/em_duon_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/porky/em_porky_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/metaridley/em_metaridley_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/falconflyer/em_falconflyer_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/taboo/em_taboo_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/taboo/wnem_proc_taboo.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/masterhand/em_masterhand_param_accesser.cpp"),
            Object(Matching, "mo_enemy/sora_enemy/crazyhand/em_crazyhand_param_accesser.cpp"),
            Object(Matching, "mo_enemy/mo_enemy.cpp"),
        ],
    },
    {
        "lib": "sora_melee",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [
            Object(Matching, "mo_melee/sora_melee/so/model/so_model_module_simple.cpp"),
            Object(Matching, "mo_melee/sora_melee/so/model/so_model_virtual_node.cpp"),
            Object(Matching, "mo_melee/sora_melee/so/model/so_model_module_impl_variable.cpp"),
            Object(Matching, "mo_melee/sora_melee/so/anim/so_anim_chr.cpp"),
            Object(Matching, "mo_melee/sora_melee/so/so_controller_module_link_ref.cpp"),
            Object(Matching, "mo_melee/sora_melee/so/so_heap_module_impl.cpp"),
            Object(Matching, "mo_melee/sora_melee/so/so_module_accesser.cpp"),
            Object(Matching, "mo_melee/sora_melee/so/so_resource_module_impl.cpp"),
            Object(Matching, "mo_melee/sora_melee/so/so_general_work.cpp"),
            Object(Matching, "mo_melee/sora_melee/so/so_general_work_abstract.cpp"),
            Object(Matching, "mo_melee/sora_melee/so/so_general_work_simple.cpp"),
            Object(Matching, "mo_melee/sora_melee/so/anim/so_anim_cmd_interpreter_effect.cpp"),
            Object(NonMatching, "mo_melee/sora_melee/so/team/so_team_module_impl.cpp"),
            Object(Matching, "mo_melee/sora_melee/so/so_photo_call_back.cpp"),
            Object(Matching, "mo_melee/sora_melee/so/so_common_data_accesser.cpp"),
            Object(Matching, "mo_melee/sora_melee/ft/ft_class_info.cpp"),
            Object(Matching, "mo_melee/sora_melee/ft/ft_team.cpp"),
            Object(Matching, "mo_melee/sora_melee/ft/ft_extend_param_accesser.cpp"),
            Object(Matching, "mo_melee/sora_melee/ft/ft_fighter_build_data.cpp"),
            Object(Matching, "mo_melee/sora_melee/st/st_common_gimmick.cpp"),
            Object(Matching, "mo_melee/mo_melee.cpp"),
        ],
    },
    {
        "lib": "sora_menu_boot",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_menu_challenger",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [
            Object(Matching, "mo_menu/sora_menu_challenger/mu_challenger_approach.cpp"),
        ],
    },
    {
        "lib": "sora_menu_collect_viewer",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_menu_edit",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_menu_event",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_menu_fig_get_demo",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_menu_friend_list",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_menu_game_over",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_menu_intro",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_menu_main",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_menu_name",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_menu_qm",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_menu_replay",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_menu_rule",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_menu_sel_char",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_menu_sel_char_access",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_menu_sel_stage",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_menu_simple_ending",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_menu_snap_shot",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_menu_time_result",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_menu_title",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_menu_title_sunset",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_menu_tour",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_menu_watch",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_minigame",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "sora_scene",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [
            Object(Matching, "mo_scene/sora_scene/sc_demo.cpp"),
            Object(Matching, "mo_scene/sora_scene/sc_tutorial.cpp"),
            Object(Matching, "mo_scene/sora_scene/sc_staffroll.cpp"),
            Object(Matching, "mo_scene/sora_scene/sc_seal_list.cpp"),
            Object(Matching, "mo_scene/sora_scene/sc_seal_disp.cpp"),
            Object(Matching, "mo_scene/sora_scene/sc_net_time_result.cpp"),
            Object(Matching, "mo_scene/sora_scene/sc_adv_selchar.cpp"),
            Object(Matching, "mo_scene/sora_scene/sc_adv_saveload.cpp"),
            Object(Matching, "mo_scene/sora_scene/sc_adv_diff.cpp"),
            Object(Matching, "mo_scene/sora_scene/sc_adv_result.cpp"),
            Object(NonMatching, "mo_scene/sora_scene/sc_adv_gameover.cpp"),
            Object(Matching, "mo_scene/mo_scene.cpp"),
        ],
    },
    {
        "lib": "st_battle",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_battles",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [
            Object(NonMatching, "mo_stage/st_battles/st_battles.cpp"),
            Object(NonMatching, "mo_stage/st_battles/gr_battles.cpp"),
        ],
    },
    {
        "lib": "st_config",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [
            Object(Matching, "mo_stage/st_config/st_config.cpp"),
            Object(Matching, "mo_stage/st_config/gr_config.cpp"),
			],
    },
    {
        "lib": "st_crayon",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [
            Object(Matching, "mo_stage/st_crayon/st_crayon.cpp"),
            Object(Matching, "mo_stage/st_crayon/gr_crayon_yakumono.cpp"),
        ],
    },
    {
        "lib": "st_croll",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_dolpic",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_donkey",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_dxbigblue",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [
            Object(Matching, "mo_stage/st_dxbigblue/gr_dxbigblue.cpp"),
        ],
    },
    {
        "lib": "st_dxcorneria",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_dxgarden",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_dxgreens",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_dxonett",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_dxpstadium",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_dxrcruise",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_dxshrine",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [
			Object(Matching, "mo_stage/st_dxshrine/st_dxshrine.cpp"),
			Object(Matching, "mo_stage/st_dxshrine/gr_dxshrine.cpp"),
			],
    },
    {
        "lib": "st_dxyorster",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_dxzebes",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_earth",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_emblem",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [
			Object(Matching, "mo_stage/st_emblem/st_emblem.cpp"),
            ],
    },
    {
        "lib": "st_famicom",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_final",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [
            Object(Matching, "mo_stage/st_final/st_final.cpp"),
            Object(Matching, "mo_stage/st_final/gr_final.cpp"),
			],
    },
    {
        "lib": "st_fzero",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_greenhill",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_gw",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [
            Object(Matching, "mo_stage/st_gw/gr_gw_scene.cpp"),
            Object(Matching, "mo_stage/st_gw/gr_gw_scene_chef.cpp"),
            Object(Matching, "mo_stage/st_gw/gr_gw_scene_lion.cpp"),
            Object(Matching, "mo_stage/st_gw/gr_gw_scene_oil.cpp"),
            Object(Matching, "mo_stage/st_gw/gr_gw_fire_etc.cpp"),
        ],
    },
    {
        "lib": "st_halberd",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_heal",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_homerun",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [
            Object(NonMatching, "mo_stage/st_homerun/st_homerun.cpp"),
            Object(NonMatching, "mo_stage/st_homerun/gr_homerun.cpp"),
        ],
    },
    {
        "lib": "st_ice",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_jungle",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_kart",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_madein",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_mansion",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_mariopast",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_metalgear",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_newpork",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_norfair",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_oldin",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_orpheon",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_otrain",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [
            Object(Matching, "mo_stage/st_otrain/st_onlinetrainning.cpp"),
        ],
    },
    {
        "lib": "st_palutena",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_pictchat",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_pirates",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_plankton",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_stadium",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_stageedit",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_starfox",
        "mw_version": config.linker_version,
        "cflags": cflags_st_starfox,
        "host": False,
        "objects": [
            Object(Matching, "mo_stage/st_starfox/st_starfox.cpp"),
        ],
    },
    {
        "lib": "st_tbreak",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
    {
        "lib": "st_tengan",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [
            Object(NonMatching, "mo_stage/st_tengan/st_tengan.cpp"),
            Object(Matching, "mo_stage/st_tengan/gr_tengan.cpp"),
            Object(Matching, "mo_stage/st_tengan/gr_tengan_bg.cpp"),
            Object(Matching, "mo_stage/st_tengan/gr_tengan_floor.cpp"),
            Object(Matching, "mo_stage/st_tengan/gr_tengan_ashiba.cpp"),
        ],
    },
    {
        "lib": "st_village",
        "mw_version": config.linker_version,
        "cflags": cflags_rel,
        "host": False,
        "objects": [],
    },
]

# Optional extra categories for progress tracking
# Adjust as desired for your project
config.progress_categories = [
    # ProgressCategory("game", "Game Code"),
    # ProgressCategory("sdk", "SDK Code"),
    ProgressCategory("rvl", "DOL > RVL SDK"),
]

# One category per RVL SDK module, listed after "rvl" so they print as its breakdown
rvl_modules = sorted(
    {
        rvl_module(obj.name)
        for lib in config.libs
        if lib["lib"] == "RVL_SDK"
        for obj in lib["objects"]
    }
)
config.progress_categories += [
    ProgressCategory(f"rvl_{module}", f"DOL > RVL SDK > {module}")
    for module in rvl_modules
]

# Same for NW4R
config.progress_categories.append(ProgressCategory("nw4r", "DOL > NW4R"))
nw4r_modules = sorted(
    {
        obj.name.split("/")[1]
        for lib in config.libs
        if lib["lib"] == "NW4R"
        for obj in lib["objects"]
    }
)
config.progress_categories += [
    ProgressCategory(f"nw4r_{module}", f"DOL > NW4R > {module}")
    for module in nw4r_modules
]
config.progress_each_module = args.verbose
# Per-module RVL/NW4R lines stay in report.json, but only print with --verbose
config.print_progress_categories = (
    True if args.verbose else ["dol", "modules", "rvl", "nw4r"]
)

if args.mode == "configure":
    # Write build.ninja and objdiff.json
    generate_build(config)
elif args.mode == "progress":
    # Print progress and write progress.json
    calculate_progress(config)
else:
    sys.exit("Unknown mode: " + args.mode)
