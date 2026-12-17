#include <gf/gf_archive.h>
#include <gm/gm_lib.h>
#include <memory.h>
#include <nw4r/g3d/res/g3d_resfile.h>
#include <st/stage.h>
#include <st/st_class_info.h>
#include <st/st_melee.h>
#include <st_battles/gr_battles.h>
#include <st_battles/st_battles.h>
#include <types.h>

stClassInfoImpl<Stages::BattleFieldS, stBattleFieldS> stBattleFieldS::bss_loc_14;

stBattleFieldS::stBattleFieldS() : stMelee("stBattleFieldS", Stages::BattleFieldS) { }

stBattleFieldS* stBattleFieldS::create() {
    return new (Heaps::StageInstance) stBattleFieldS;
}

stBattleFieldS::~stBattleFieldS() {
    releaseArchive();
}

bool stBattleFieldS::loading() {
    return true;
}

void stBattleFieldS::createObj() {
    testStageParamInit(m_fileData, 0xA);
    testStageDataInit(m_fileData, 0x14, 1);

    grBattleFieldS* ground = grBattleFieldS::create(1, "", "grBattleFieldMainBg");
    if (ground != nullptr) {
        addGround(ground);
        ground->startup(m_fileData, 0, gfSceneRoot::Layer_Ground);
    }

    createCollision(m_fileData, 2, NULL);
    initCameraParam();

    nw4r::g3d::ResFile posData(m_fileData->getData(Data_Type_Model, 0x64, 0xfffe));
    if (posData.ptr()) {
        nw4r::g3d::ResFile copyPosData = posData;
        createStagePositions(&copyPosData);
    } else {
        createStagePositions();
    }

    createWind2ndOnly();
    loadStageAttrParam(m_fileData, 0x1E);

    nw4r::g3d::ResFileData* scnData = static_cast<nw4r::g3d::ResFileData*>(m_fileData->getData(Data_Type_Scene, 0, 0xfffe));
    registScnAnim(scnData, 0);

    initPosPokeTrainer(1, 0);
    createObjPokeTrainer(m_fileData, 0x65, "PokeTrainer00", m_pokeTrainerPos, 0x0);
}

void stBattleFieldS::update(float deltaFrame) { }
