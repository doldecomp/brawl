#include <st_homerun/gr_homerun.h>
#include <ec/ec_mgr.h>
#include <memory.h>
#include <snd/snd_system.h>
#include <stdio.h>
#include <stdlib.h>

// -----------------------------------------------------------------------------
// grHomerun
// -----------------------------------------------------------------------------

grHomerun::grHomerun(const char* taskName) : grYakumono(taskName) {
    m_state = 0;
    m_timer = 0.0f;
    setupMelee();
}

grHomerun::~grHomerun() { }

void grHomerun::update(float deltaFrame) {
    m_timer -= deltaFrame;
    if (m_timer < 0.0f) {
        m_timer = 0.0f;
    }
}

// -----------------------------------------------------------------------------
// grHomerunBg
// -----------------------------------------------------------------------------

grHomerunBg::grHomerunBg(const char* taskName) : grHomerun(taskName) {
    m_stageStatePtr = nullptr;
    m_unk15c = 0;
    m_unk160 = 0.0f;
    m_unk164 = 0.0f;
    m_barrierStatePtr = nullptr;
    m_barrierHpPtr = nullptr;
    m_sandbagTaskIdPtr = nullptr;
    m_batTaskIdPtr = nullptr;
    m_distancePtr = nullptr;
    m_isHitPtr = nullptr;
    m_collDataPtr = nullptr;
    m_unk184 = 0;
    m_unk188 = 0;
    m_unk18c = 0;
    m_unk190 = 0;
    m_prevSandbagY = 0.0f;
}

grHomerunBg::~grHomerunBg() { }

grHomerunBg* grHomerunBg::create(int mdlIndex, const char* tgtNodeName, const char* taskName) {
    grHomerunBg* ground = new (Heaps::StageInstance) grHomerunBg(taskName);
    if (ground) {
        ground->setMdlIndex(mdlIndex);
        ground->setTgtNode(tgtNodeName);
    }
    return ground;
}

void grHomerunBg::update(float deltaFrame) {
    grHomerun::update(deltaFrame);
}

void grHomerunBg::onDamage(int index, soDamage* damage, soDamageAttackerInfo* attackerInfo) {
    // Handles barrier damage/break state transitions when hit by the sandbag
    if (m_barrierHpPtr != nullptr && m_barrierStatePtr != nullptr) {
        if (*m_barrierHpPtr <= 0.0f) {
            *m_barrierHpPtr = 0.0f;
            *m_barrierStatePtr = 4; // Barrier broken
        } else {
            *m_barrierStatePtr = 1; // Barrier hit
        }
    }
}

// -----------------------------------------------------------------------------
// grHomerunLoop
// -----------------------------------------------------------------------------

grHomerunLoop::grHomerunLoop(const char* taskName) : grHomerun(taskName) {
    m_loopPosData = nullptr;
    m_loopParamData = nullptr;
    m_basePosData = nullptr;
    m_camPosPtr = nullptr;
    m_scoreDistPtr = nullptr;
    m_sandbagXPtr = nullptr;
    m_loopFactorPtr = nullptr;
    m_totalDistPtr = nullptr;
    m_loopKind = 0;
    m_distRatePtr = nullptr;
}

grHomerunLoop::~grHomerunLoop() { }

// -----------------------------------------------------------------------------
// grHomerunLoopStadium
// -----------------------------------------------------------------------------

grHomerunLoopStadium::grHomerunLoopStadium(const char* taskName) : grHomerunLoop(taskName) {
    memset(_180, 0, sizeof(_180));
}

grHomerunLoopStadium::~grHomerunLoopStadium() { }

grHomerunLoopStadium* grHomerunLoopStadium::create(int mdlIndex, const char* tgtNodeName, const char* taskName) {
    grHomerunLoopStadium* ground = new (Heaps::StageInstance) grHomerunLoopStadium(taskName);
    if (ground) {
        ground->setMdlIndex(mdlIndex);
        ground->setTgtNode(tgtNodeName);
    }
    return ground;
}

void grHomerunLoopStadium::update(float deltaFrame) {
    grHomerun::update(deltaFrame);
    if (m_loopFactorPtr != nullptr && *m_loopFactorPtr > 0.0f) {
        // Hide stadium once the stage transitions into full infinite loop
        setValid(0);
    }
}

// -----------------------------------------------------------------------------
// grHomerunLoopGround
// -----------------------------------------------------------------------------

grHomerunLoopGround::grHomerunLoopGround(const char* taskName) : grHomerunLoop(taskName) {
    memset(_180, 0, sizeof(_180));
}

grHomerunLoopGround::~grHomerunLoopGround() { }

grHomerunLoopGround* grHomerunLoopGround::create(int mdlIndex, const char* tgtNodeName, const char* taskName) {
    grHomerunLoopGround* ground = new (Heaps::StageInstance) grHomerunLoopGround(taskName);
    if (ground) {
        ground->setMdlIndex(mdlIndex);
        ground->setTgtNode(tgtNodeName);
    }
    return ground;
}

void grHomerunLoopGround::update(float deltaFrame) {
    grHomerun::update(deltaFrame);
}

// -----------------------------------------------------------------------------
// grHomerunLoopSky
// -----------------------------------------------------------------------------

grHomerunLoopSky::grHomerunLoopSky(const char* taskName) : grHomerunLoop(taskName) {
    m_skyPos.m_x = 0.0f;
    m_skyPos.m_y = 0.0f;
    m_skyPos.m_z = 0.0f;
}

grHomerunLoopSky::~grHomerunLoopSky() { }

grHomerunLoopSky* grHomerunLoopSky::create(int mdlIndex, const char* tgtNodeName, const char* taskName) {
    grHomerunLoopSky* ground = new (Heaps::StageInstance) grHomerunLoopSky(taskName);
    if (ground) {
        ground->setMdlIndex(mdlIndex);
        ground->setTgtNode(tgtNodeName);
    }
    return ground;
}

void grHomerunLoopSky::update(float deltaFrame) {
    grHomerun::update(deltaFrame);
    if (m_state == 0) {
        setValid(0);
        m_state = 1;
    } else if (m_state == 1) {
        m_state = 2;
    }
}

// -----------------------------------------------------------------------------
// grHomerunLoopFloor
// -----------------------------------------------------------------------------

grHomerunLoopFloor::grHomerunLoopFloor(const char* taskName) : grHomerunLoop(taskName) {
    m_floorIndex = 0;
}

grHomerunLoopFloor::~grHomerunLoopFloor() { }

grHomerunLoopFloor* grHomerunLoopFloor::create(int mdlIndex, const char* tgtNodeName, const char* taskName) {
    grHomerunLoopFloor* ground = new (Heaps::StageInstance) grHomerunLoopFloor(taskName);
    if (ground) {
        ground->setMdlIndex(mdlIndex);
        ground->setTgtNode(tgtNodeName);
    }
    return ground;
}

void grHomerunLoopFloor::update(float deltaFrame) {
    grHomerun::update(deltaFrame);
}

// -----------------------------------------------------------------------------
// grHomerunScore
// -----------------------------------------------------------------------------

grHomerunScore::grHomerunScore(const char* taskName) : grHomerun(taskName) {
    m_boardPosPtr = nullptr;
    m_numberPosPtr = nullptr;
    m_camPosPtr = nullptr;
    m_limitPosPtr = nullptr;
    m_scoreDistPtr = nullptr;
    m_totalDistPtr = nullptr;
    m_sandbagXPtr = nullptr;
    m_loopFactorPtr = nullptr;
    memset(m_numNodeIdx, 0, sizeof(m_numNodeIdx));
}

grHomerunScore::~grHomerunScore() { }

grHomerunScore* grHomerunScore::create(int mdlIndex, const char* tgtNodeName, const char* taskName) {
    grHomerunScore* ground = new (Heaps::StageInstance) grHomerunScore(taskName);
    if (ground) {
        ground->setMdlIndex(mdlIndex);
        ground->setTgtNode(tgtNodeName);
    }
    return ground;
}

void grHomerunScore::update(float deltaFrame) {
    grHomerun::update(deltaFrame);
    if (m_scoreDistPtr == nullptr) {
        return;
    }
    if (m_state == 0) {
        m_state = 1;
    }
    if (m_state == 1) {
        m_state = 2;
    }
    if (*m_scoreDistPtr == 0) {
        setValid(0);
        m_state = 8;
        return;
    }
    if (m_state == 8) {
        m_state = 2;
    }
    setValid(1);

    if (m_boardPosPtr != nullptr && m_camPosPtr != nullptr && m_limitPosPtr != nullptr) {
        const float boardScale = 3000.0f / 400.0f;
        if (m_loopFactorPtr != nullptr && *m_loopFactorPtr <= 120.0f) {
            m_boardPosPtr->m_x = m_camPosPtr->m_x + (*m_scoreDistPtr * 10.0f) / boardScale;
        } else if (m_sandbagXPtr != nullptr) {
            m_boardPosPtr->m_x = 120.0f + ((*m_scoreDistPtr * 10.0f - *m_sandbagXPtr) / boardScale);
        }
        if (m_boardPosPtr->m_x < m_limitPosPtr->m_x - 30.0f) {
            *m_scoreDistPtr += 600;
        }
    }
}

// -----------------------------------------------------------------------------
// grHomerunNumber
// -----------------------------------------------------------------------------

grHomerunNumber::grHomerunNumber(const char* taskName) : grHomerun(taskName) {
    m_posPtr = nullptr;
    m_scoreDistPtr = nullptr;
    m_cachedScore = 0;
    m_digitKind = 0;
    memset(_168, 0, sizeof(_168));
}

grHomerunNumber::~grHomerunNumber() { }

grHomerunNumber* grHomerunNumber::create(int mdlIndex, const char* tgtNodeName, const char* taskName) {
    grHomerunNumber* ground = new (Heaps::StageInstance) grHomerunNumber(taskName);
    if (ground) {
        ground->setMdlIndex(mdlIndex);
        ground->setTgtNode(tgtNodeName);
    }
    return ground;
}

void grHomerunNumber::update(float deltaFrame) {
    grHomerun::update(deltaFrame);
    if (m_scoreDistPtr == nullptr) {
        return;
    }
    if (*m_scoreDistPtr == 0) {
        setValid(0);
        m_state = 8;
        return;
    }
    if (m_state == 8) {
        m_state = 2;
    }
    if (*m_scoreDistPtr != m_cachedScore) {
        setValid(1);
        m_cachedScore = *m_scoreDistPtr;
    }
}

// -----------------------------------------------------------------------------
// grHomerunBarrier
// -----------------------------------------------------------------------------

grHomerunBarrier::grHomerunBarrier(const char* taskName) : grHomerun(taskName) {
    m_barrierStatePtr = nullptr;
    m_barrierHpPtr = nullptr;
    m_prevState = 0;
    m_nextState = 0;
    memset(_164, 0, sizeof(_164));
    m_animTimer = 0.0f;
}

grHomerunBarrier::~grHomerunBarrier() { }

grHomerunBarrier* grHomerunBarrier::create(int mdlIndex, const char* tgtNodeName, const char* taskName) {
    grHomerunBarrier* ground = new (Heaps::StageInstance) grHomerunBarrier(taskName);
    if (ground) {
        ground->setMdlIndex(mdlIndex);
        ground->setTgtNode(tgtNodeName);
    }
    return ground;
}

void grHomerunBarrier::setBarrierMotion(int animIndex, int unk, bool loop, float* outDuration) {
    changeNodeAnim(animIndex, 0);
    setMotionFrame(0.0f, 0);
    setMotionLoop(loop, 0);
    if (outDuration != nullptr) {
        *outDuration = 30.0f;
    }
}

void grHomerunBarrier::update(float deltaFrame) {
    grHomerun::update(deltaFrame);
    if (m_barrierStatePtr == nullptr) {
        return;
    }

    if (m_state == 0) {
        setBarrierMotion(3, 0, true, nullptr);
        setValid(0);
        m_state = 1;
    } else if (m_state == 1 || m_state == 3) {
        u8 cur = *m_barrierStatePtr;
        if (cur == 1) {
            setBarrierMotion(0, 0, true, &m_animTimer);
            setValid(1);
            g_sndSystem->playSE(snd_se_Homerun_barrier, 0, 0, 0, -1);
            *m_barrierStatePtr = 2;
            m_prevState = *m_barrierStatePtr;
            m_nextState = 0;
            m_state = 3;
        } else if (cur == 3) {
            setBarrierMotion(1, 0, true, &m_animTimer);
            setValid(1);
            g_sndSystem->playSE(snd_se_Homerun_barrier_off, 0, 0, 0, -1);
            m_prevState = *m_barrierStatePtr;
            m_nextState = 5;
            m_state = 6;
        }
    }

    if (*m_barrierStatePtr == 4) {
        setBarrierMotion(2, 0, true, &m_animTimer);
        setValid(1);
        g_sndSystem->playSE(snd_se_Homerun_barrier_crash, 0, 0, 0, -1);
        m_prevState = *m_barrierStatePtr;
        m_nextState = 5;
        *m_barrierStatePtr = 5;
        m_state = 7;
    }

    if (m_state == 3 || m_state == 6 || m_state == 7) {
        m_animTimer -= deltaFrame;
        if (m_animTimer <= 0.0f) {
            m_animTimer = 0.0f;
            *m_barrierStatePtr = m_nextState;
            m_state = 0;
        }
    }
}
