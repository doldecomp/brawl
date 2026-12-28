#include <cm/cm_camera_controller.h>
#include <gf/gf_3d_scene.h>
#include <gf/gf_archive.h>
#include <gm/gm_global.h>
#include <gm/gm_lib.h>
#include <gr/gr_madein.h>
#include <memory.h>
#include <nw4r/g3d/res/g3d_resfile.h>
#include <nw4r/math/math_triangular.h>
#include <st/stage.h>
#include <st/st_class_info.h>
#include <st/st_melee.h>
#include <stdio.h>
#include <types.h>

#include <st_battle/gr_battle.h>
#include <st_battle/st_battle.h>

stClassInfoImpl<Stages::BattleField, stBattleField> stBattleField::bss_loc_14;

stBattleField* stBattleField::create() {
    return new (Heaps::StageInstance) stBattleField;
}

stBattleField::stBattleField() : stMelee("stBattleField", Stages::BattleField) {
    for (int i = 0; i < 5; i++) {
        m_kumiteEnemyPos[i].m_x = 0.0f;
        m_kumiteEnemyPos[i].m_y = 0.0f;
        m_kumiteEnemyPos[i].m_z = 0.0f;
    }
    for (int i = 0; i < 4; i++) {
        m_kumiteBossPos[i].m_x = 0.0f;
        m_kumiteBossPos[i].m_y = 0.0f;
        m_kumiteBossPos[i].m_z = 0.0f;
    }
    for (int i = 0; i < 2; i++) {
        m_kumiteFighterPos[i].m_x = 0.0f;
        m_kumiteFighterPos[i].m_y = 0.0f;
        m_kumiteFighterPos[i].m_z = 0.0f;
    }
}

stBattleField::~stBattleField() {
    releaseArchive();
}

bool stBattleField::loading() {
    return true;
}

void stBattleField::createObj() {
    testStageParamInit(m_fileData, 0xA);
    testStageDataInit(m_fileData, 0x14, 1);

    addGround(grBattleField::create(2, "", "grBattleFieldSky"));
    addGround(grBattleField::create(3, "", "grBattleFieldSun"));
    addGround(grBattleField::create(4, "", "grBattleFieldMoon"));
    addGround(grBattleField::create(5, "", "grBattleFieldStar"));
    addGround(grBattleField::create(6, "", "grBattleFieldCloud"));
    addGround(grBattleField::create(1, "", "grBattleFieldMainBg"));
    addGround(grBattleField::create(7, "", "grBattleFieldCrystal"));
    addGround(grBattleField::create(9, "", "grBattleFieldClock"));
    addGround(grBattleField::create(10, "zStgBattleFieldStage", "grBattleFieldStage"));
    addGround(grBattleField::create(11, "zStgBattleFieldAshiba01", "grBattleFieldAshiba01"));
    addGround(grBattleField::create(12, "zStgBattleFieldAshiba02", "grBattleFieldAshiba02"));
    addGround(grBattleField::create(13, "zStgBattleFieldAshiba03", "grBattleFieldAshiba03"));
    addGround(grBattleField::create(8, "", "grBattleFieldFlare"));

    u32 groundNum = getGroundNum();
    for (u32 i = 0; i != groundNum; i++) {
        Ground* ground = getGround(i);
        if (ground != NULL) {
            ground->startup(m_fileData, 0, gfSceneRoot::Layer_Ground);
            ground->setStageData(m_stageData);
            ground->setDontMoveGround();
        }
    }

    createCollision(m_fileData, 2, NULL);

    grMadein* kumiteNode = grMadein::create(200, "", "KumiteNode", Heaps::StageInstance);
    if (kumiteNode != NULL) {
        kumiteNode->startup(m_fileData, 0, gfSceneRoot::Layer_Ground);
        kumiteNode->initializeEntity();
        kumiteNode->startEntity();
        kumiteNode->setNode();
        char nodeName[64];
        for (int i = 0; i < 5; i++) {
            sprintf(nodeName, "hyakunin_enemy_start%d", i);
            kumiteNode->getNodePosition(&m_kumiteEnemyPos[i], 0, nodeName);
        }
        for (int i = 0; i < 4; i++) {
            sprintf(nodeName, "hyakunin_boss_start%d", i);
            kumiteNode->getNodePosition(&m_kumiteBossPos[i], 0, nodeName);
        }
        for (int i = 0; i < 2; i++) {
            sprintf(nodeName, "hyakunin_fighter_start%d", i);
            kumiteNode->getNodePosition(&m_kumiteFighterPos[i], 0, nodeName);
        }
        kumiteNode->endEntity();
        kumiteNode->setVisibility(1);
    }

    initCameraParam();
    nw4r::g3d::ResFile posData(m_fileData->getData(Data_Type_Model, 0x64, 0xFFFE));
    if (posData.ptr()) {
        nw4r::g3d::ResFile copyPosData = posData;
        createStagePositions(&copyPosData);
    } else {
        createStagePositions();
    }
    createWind2ndOnly();
    loadStageAttrParam(m_fileData, 0x1E);
    nw4r::g3d::ResFileData* scnData = static_cast<nw4r::g3d::ResFileData*>(m_fileData->getData(Data_Type_Scene, 0, 0xFFFE));
    registScnAnim(scnData, 0);
    initPosPokeTrainer(1, 0);
    createObjPokeTrainer(m_fileData, 0x65, "PokeTrainer00", m_pokeTrainerPos, 0);
}

void stBattleField::update(float deltaFrame) {
    stParam* param = m_stageParam;
    if (param == NULL) {
        return;
    }

    float currentFrame = 0.0f;
    if (g_gfSceneRoot->m_anmScnRes != NULL) {
        currentFrame = reinterpret_cast<nw4r::g3d::AnmScn*>(g_gfSceneRoot->m_anmScnRes)->GetFrame();
    }

    if (currentFrame >= 0.0f && currentFrame <= 6000.0f) {
        float t = currentFrame / 6000.0f;
        if (t < 0.0f) {
            t = 0.0f;
        } else if (t > 1.0f) {
            t = 1.0f;
        }
        nw4r::math::SinFIdx(static_cast<u16>(32768.0f * t) * 0.00390625f);
        param->m_shadowPitch = -40.0f;

        float t2 = currentFrame / 6000.0f;
        if (t2 < 0.0f) {
            t2 = 0.0f;
        } else if (t2 > 1.0f) {
            t2 = 1.0f;
        }
        param->m_shadowYaw = -120.0f + 240.0f * t2;
        *(float*)&param->_26[0] = 0.0f;
        _0xA0[8] = 1;
    } else {
        param->m_shadowPitch = 40.0f;
        param->m_shadowYaw = 0.0f;
        *(float*)&param->_26[0] = 0.0f;
    }
}

void stBattleField::getFighterStartPos(Vec3f* startPos, int fighterIndex) {
    GameMode mode = g_GameGlobal->m_modeMelee->m_meleeInitData.m_gameMode;
    if (mode == Game_Mode_Kumite || mode == Game_Mode_Net_Kumite) {
        if (fighterIndex >= 20) {
            *startPos = m_kumiteEnemyPos[(fighterIndex - 20) % 5];
            return;
        }
        if (fighterIndex >= 10) {
            *startPos = m_kumiteBossPos[(fighterIndex - 10) % 5];
            return;
        }
        *startPos = m_kumiteFighterPos[fighterIndex % 2];
        return;
    }
    stMelee::getFighterStartPos(startPos, fighterIndex);
}
