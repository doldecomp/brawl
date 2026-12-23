#include <cm/cm_camera_controller.h>
#include <gf/gf_archive.h>
#include <gm/gm_global.h>
#include <gm/gm_lib.h>
#include <it/it_manager.h>
#include <memory.h>
#include <nw4r/g3d/res/g3d_resfile.h>
#include <snd/snd_id.h>
#include <snd/snd_system.h>
#include <st/stage.h>
#include <st/st_class_info.h>
#include <st/st_melee.h>
#include <st_homerun/gr_homerun.h>
#include <st_homerun/st_homerun.h>
#include <types.h>

stClassInfoImpl<Stages::HomeRunContest, stHomerun> stHomerun::bss_loc_14;

stHomerun::stHomerun() : stMelee("stHomerun", Stages::HomeRunContest) {
    m_gameState = 0;
    m_stateTimer = 0.0f;
    m_stopTimer = 0.0f;
    m_distanceRate = 0.0f;
    m_resultTimer = 0.0f;
    m_sandbag = nullptr;
    m_bat = nullptr;
    m_isSandbagInit = 0;
    m_isBatInit = 0;
    m_prevSandbagY = 0.0f;
    m_cameraState = 0;
    m_cameraTimer = 0.0f;
    m_cameraMode = 0;
    m_zoomFactor = 0.0f;

    memset(_20c, 0, sizeof(_20c));
    memset(_230, 0, sizeof(_230));
    memset(_254, 0, sizeof(_254));
    memset(_278, 0, sizeof(_278));
    memset(_28c, 0, sizeof(_28c));

    m_isGameStarted = 0;
    m_isOutOfBounds = 0;
    m_isFinished = 0;
    m_prevHeight = 0.0f;

    memset(m_loopPos, 0, sizeof(m_loopPos));
    memset(m_loopBasePos, 0, sizeof(m_loopBasePos));
    memset(m_skyPos, 0, sizeof(m_skyPos));
    memset(m_scoreBoardPos, 0, sizeof(m_scoreBoardPos));
    memset(m_numberPos, 0, sizeof(m_numberPos));
    memset(m_stadiumPos, 0, sizeof(m_stadiumPos));

    m_startPos.m_x = 0.0f;
    m_startPos.m_y = 0.0f;
    m_startPos.m_z = 0.0f;
    m_sandbagX = 0.0f;
    m_prevSandbagX = 0.0f;
    m_totalDist = 0.0f;
    m_loopFactor = 0.0f;

    memset(m_scoreDist, 0, sizeof(m_scoreDist));

    m_displayDist = 0.0f;
    m_displayDistCopy = 0.0f;
    m_bestScore1P = 0.0f;
    m_bestScoreCoop = 0.0f;
    m_bestScoreMulti = 0.0f;
    m_barrierState = 0;
    m_barrierHp = 0.0f;
    m_sandbagTaskId = 0;
    m_batTaskId = 0;
    m_sandbagVelX = 0.0f;
    m_isHit = 0;
    m_unk5d5 = 0;
    m_unk5d6 = 0;

    m_camEye.m_x = 0.0f;
    m_camEye.m_y = 0.0f;
    m_camEye.m_z = 0.0f;
    m_camTarget.m_x = 0.0f;
    m_camTarget.m_y = 0.0f;
    m_camTarget.m_z = 0.0f;

    for (int i = 0; i < 6; i++) {
        m_sndHandle[i] = -1;
    }

    m_workTask = nullptr;
    m_workData = nullptr;
}

stHomerun* stHomerun::create() {
    return new (Heaps::StageInstance) stHomerun;
}

stHomerun::~stHomerun() {
    releaseArchive();
}

bool stHomerun::loading() {
    return true;
}

void stHomerun::createObj() {
    testStageParamInit(m_fileData, 0xA);
    testStageDataInit(m_fileData, 0x14, 8);
    initCameraParam();

    createBgObj(0);

    for (int i = 1; i <= 6; i++) {
        createLoopObj(i);
    }
    for (int i = 7; i <= 12; i++) {
        createScoreObj(i);
    }
    for (int i = 13; i <= 36; i++) {
        createNumberObj(i);
    }
    createBarrierObj(37);
    createFloorObjs();

    createCollision(m_fileData, 2, NULL);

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

void stHomerun::createBgObj(int index) {
    if (index != 0) {
        return;
    }
    grHomerunBg* ground = grHomerunBg::create(1, "", "grHomerunMainBg");
    if (ground != nullptr) {
        addGround(ground);
        ground->startup(m_fileData, 0, gfSceneRoot::Layer_Ground);
        ground->setStageData(m_stageData);
        ground->setBarrierStatePtr(&m_barrierState);
        ground->setBarrierHpPtr(&m_barrierHp);
        ground->setSandbagTaskIdPtr(&m_sandbagTaskId);
        ground->setBatTaskIdPtr(&m_batTaskId);
        ground->setDistancePtr(&m_sandbagVelX);
        ground->setIsHitPtr(&m_isHit);
        ground->setDistanceRatePtr(&m_distanceRate);
    }
}

void stHomerun::createLoopObj(int index) {
    grHomerunLoop* ground = nullptr;
    u8 kind = 0;

    switch (index) {
    case 1:
        ground = grHomerunLoopGround::create(10, "LOOP_GROUND", "grHomerunLoopGround");
        kind = 11;
        break;
    case 2:
        ground = grHomerunLoopSky::create(11, "Loop_Sky", "grHomerunLoopSkyA");
        kind = 2;
        break;
    case 3:
        ground = grHomerunLoopSky::create(11, "Loop_Sky", "grHomerunLoopSkyB");
        kind = 3;
        break;
    case 4:
        ground = grHomerunLoopSky::create(11, "Loop_Sky", "grHomerunLoopSkyC");
        kind = 4;
        break;
    case 5:
        ground = grHomerunLoopSky::create(11, "Loop_Sky", "grHomerunLoopSkyD");
        kind = 5;
        break;
    case 6:
        ground = grHomerunLoopStadium::create(12, "LOOP_STADIUM", "grHomerunLoopStadium");
        kind = 6;
        break;
    default:
        break;
    }

    if (ground != nullptr) {
        addGround(ground);
        ground->startup(m_fileData, 0, gfSceneRoot::Layer_Ground);
        ground->setStageData(m_stageData);
        ground->setLoopPosData(m_loopPos);
        ground->setSkyPosData(m_skyPos);
        ground->setScoreBoardPosData(m_scoreBoardPos);
        ground->setStadiumPosData(m_stadiumPos);
        ground->setScoreDistPtr(m_scoreDist);
        ground->setSandbagXPtr(&m_sandbagX);
        ground->setLoopFactorPtr(&m_loopFactor);
        ground->setLoopKind(kind);
        ground->setDistRatePtr(&m_distanceRate);
    }
}

void stHomerun::createScoreObj(int index) {
    const char* taskNames[6] = {
        "grHomerunScoreA", "grHomerunScoreB", "grHomerunScoreC",
        "grHomerunScoreD", "grHomerunScoreE", "grHomerunScoreF"
    };
    if (index < 7 || index > 12) {
        return;
    }
    grHomerunScore* ground = grHomerunScore::create(30, "SCORE_BOARD", taskNames[index - 7]);
    if (ground != nullptr) {
        addGround(ground);
        ground->startup(m_fileData, 0, gfSceneRoot::Layer_Ground);
        ground->setStageData(m_stageData);
    }
}

void stHomerun::createNumberObj(int index) {
    const char* taskNames[24] = {
        "grHomerunNumberA1", "grHomerunNumberA10", "grHomerunNumberA100", "grHomerunNumberA1000",
        "grHomerunNumberB1", "grHomerunNumberB10", "grHomerunNumberB100", "grHomerunNumberB1000",
        "grHomerunNumberC1", "grHomerunNumberC10", "grHomerunNumberC100", "grHomerunNumberC1000",
        "grHomerunNumberD1", "grHomerunNumberD10", "grHomerunNumberD100", "grHomerunNumberD1000",
        "grHomerunNumberE1", "grHomerunNumberE10", "grHomerunNumberE100", "grHomerunNumberE1000",
        "grHomerunNumberF1", "grHomerunNumberF10", "grHomerunNumberF100", "grHomerunNumberF1000"
    };
    if (index < 13 || index > 36) {
        return;
    }
    grHomerunNumber* ground = grHomerunNumber::create(40, "NUMBER", taskNames[index - 13]);
    if (ground != nullptr) {
        addGround(ground);
        ground->startup(m_fileData, 0, gfSceneRoot::Layer_Ground);
        ground->setStageData(m_stageData);
    }
}

void stHomerun::createBarrierObj(int index) {
    if (index != 37) {
        return;
    }
    grHomerunBarrier* ground = grHomerunBarrier::create(60, "EffStgHomerunBarrier", "grHomerunBarrier");
    if (ground != nullptr) {
        addGround(ground);
        ground->startup(m_fileData, 0, gfSceneRoot::Layer_Ground);
        ground->setStageData(m_stageData);
    }
}

void stHomerun::createFloorObjs() {
    int colorIdx = 0;
    for (int i = 0; i < 12; i++) {
        createFloorObj(i, colorIdx);
        colorIdx++;
        if (colorIdx == 3) {
            colorIdx = 0;
        }
    }
}

void stHomerun::createFloorObj(int index, int colorIndex) {
    grHomerunLoopFloor* ground = nullptr;
    switch (colorIndex) {
    case 0:
        ground = grHomerunLoopFloor::create(20, "LOOP_GROUND_FEET_01", "grHomerunFloorY");
        break;
    case 1:
        ground = grHomerunLoopFloor::create(21, "LOOP_GROUND_FEET_02", "grHomerunFloorR");
        break;
    case 2:
        ground = grHomerunLoopFloor::create(22, "LOOP_GROUND_FEET_03", "grHomerunFloorW");
        break;
    default:
        break;
    }
    if (ground != nullptr) {
        addGround(ground);
        ground->startup(m_fileData, 0, gfSceneRoot::Layer_Ground);
        ground->setStageData(m_stageData);
        ground->setFloorIndex(static_cast<u8>(index));
    }
}

void stHomerun::update(float deltaFrame) {
    m_stateTimer -= deltaFrame;
    if (m_stateTimer < 0.0f) {
        m_stateTimer = 0.0f;
    }
    m_resultTimer -= deltaFrame;
    if (m_resultTimer < 0.0f) {
        m_resultTimer = 0.0f;
    }

    switch (m_gameState) {
    case 0:
        m_sandbagX = 0.0f;
        m_totalDist = 0.0f;
        m_loopFactor = 0.0f;
        m_scoreDist[0] = 100;
        m_scoreDist[1] = 200;
        m_scoreDist[2] = 300;
        m_barrierState = 0;
        m_gameState = 1;
        break;

    case 1:
        if (m_isSandbagInit == 1 && m_isBatInit == 1) {
            m_startPos.m_x = m_loopPos[0].m_x - 125.0f;
            m_startPos.m_y = m_loopPos[0].m_y;
            m_startPos.m_z = 0.0f;
            m_gameState = 3;
        }
        break;

    case 3:
        if (m_isGameStarted) {
            if (m_sandbagX > 54.0f && m_sandbagVelX > 0.0f) {
                m_gameState = 4;
                m_stateTimer = 120.0f;
            }
        }
        break;

    case 4:
        if (m_sandbagVelX > 0.0f || m_sandbagVelX < 0.0f) {
            m_stopTimer = 120.0f;
        }
        m_stopTimer -= deltaFrame;
        if (m_stopTimer < 0.0f) {
            m_stopTimer = 0.0f;
        }
        if (m_stopTimer == 0.0f) {
            m_gameState = 5;
        }
        break;

    case 5:
        m_isFinished = 1;
        break;

    case 6:
        if (m_stateTimer == 0.0f) {
            m_gameState = 7;
        }
        break;

    case 7:
        m_isFinished = 1;
        break;

    case 8:
        if (m_resultTimer == 0.0f) {
            m_gameState = 9;
        }
        break;

    case 9:
        m_gameState = 10;
        m_resultTimer = 30.0f;
        break;

    default:
        break;
    }

    updateSound();
}

void stHomerun::updateSound() {
    updateDistance();
    updateLoopPos();
    updateCamera();
}

void stHomerun::updateDistance() {
    float prevDist = m_displayDist;
    float dist = ((m_totalDist - m_startPos.m_x) / 10.0f) * 3.28084f;
    if (dist < 0.0f) {
        dist = 0.0f;
    }
    m_displayDist = dist;
    m_displayDistCopy = dist;
    m_distanceRate = 400.0f * ((dist - 3000.0f * static_cast<int>(dist / 3000.0f)) / 3000.0f);

    if (m_gameState >= 3 && m_gameState <= 4 && m_isGameStarted) {
        if (static_cast<int>(m_displayDist / 100.0f) > static_cast<int>(prevDist / 100.0f)) {
            g_sndSystem->playSE(snd_se_Homerun_meter, 0, 0, 0, -1);
        }
    }
}

void stHomerun::updateLoopPos() {
    if (m_sandbag == nullptr) {
        return;
    }
    m_prevSandbagX = m_sandbagX;
    if (m_totalDist < 2000.0f) {
        m_totalDist += (m_sandbagX - m_prevSandbagX);
    } else {
        m_sandbagX = m_sandbagVelX;
        m_totalDist += m_sandbagVelX;
    }

    if (m_totalDist >= 2000.0f) {
        if (m_totalDist <= 3000.0f) {
            float factor = (m_totalDist - 2000.0f) / 1000.0f;
            if (factor < 0.0f) factor = 0.0f;
            if (factor > 1.0f) factor = 1.0f;
            m_loopFactor = factor;
        } else {
            m_loopFactor = 1.0f;
        }
        m_zoomFactor = 1.0f;
    } else {
        m_loopFactor = 0.0f;
        float z = m_totalDist / 2000.0f;
        if (z < 0.0f) z = 0.0f;
        if (z > 1.0f) z = 1.0f;
        m_zoomFactor = z;
    }
}

void stHomerun::updateCamera() {
    // Camera tracking handled via cmCameraController in game loop
}
