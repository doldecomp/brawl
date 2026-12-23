#pragma once

#include <StaticAssert.h>
#include <gm/gm_lib.h>
#include <it/item.h>
#include <memory.h>
#include <mt/mt_vector.h>
#include <nw4r/ut/ut_Color.h>
#include <st/st_class_info.h>
#include <st/st_melee.h>
#include <types.h>

template<typename T>
class stClassInfoImpl<Stages::HomeRunContest, T> : public stClassInfo {
public:
    stClassInfoImpl() : stClassInfo() {
        setClassInfo(Stages::HomeRunContest, this);
    }

    virtual ~stClassInfoImpl() {
        setClassInfo(Stages::HomeRunContest, 0);
    }

    virtual T* create() {
        return T::create();
    }

    virtual void preload() { }
};

class stHomerun : public stMelee {
protected:
    u8 m_gameState;                // +0x1d8
    char _pad1d9[3];
    float m_stateTimer;            // +0x1dc
    float m_stopTimer;             // +0x1e0
    float m_distanceRate;          // +0x1e4
    float m_resultTimer;           // +0x1e8
    BaseItem* m_sandbag;           // +0x1ec
    BaseItem* m_bat;               // +0x1f0
    u8 m_isSandbagInit;            // +0x1f4
    u8 m_isBatInit;                // +0x1f5
    char _pad1f6[2];
    float m_prevSandbagY;          // +0x1f8
    u8 m_cameraState;              // +0x1fc
    char _pad1fd[3];
    float m_cameraTimer;           // +0x200
    u8 m_cameraMode;               // +0x204
    char _pad205[3];
    float m_zoomFactor;            // +0x208
    char _20c[0x24];               // +0x20c .. +0x230
    char _230[0x24];               // +0x230 .. +0x254
    char _254[0x24];               // +0x254 .. +0x278
    char _278[0x14];               // +0x278 .. +0x28c
    char _28c[0x14];               // +0x28c .. +0x2a0
    u8 m_isGameStarted;            // +0x2a0
    u8 m_isOutOfBounds;            // +0x2a1
    u8 m_isFinished;               // +0x2a2
    char _pad2a3;
    float m_prevHeight;            // +0x2a4
    Vec3f m_loopPos[12];           // +0x2a8 .. +0x337
    Vec3f m_loopBasePos[12];       // +0x338 .. +0x3c7
    Vec3f m_skyPos[4];             // +0x3c8 .. +0x3f7
    Vec3f m_scoreBoardPos[6];      // +0x3f8 .. +0x43f
    Vec3f m_numberPos[24];         // +0x440 .. +0x55f
    Vec3f m_stadiumPos[2];         // +0x560 .. +0x577
    Vec3f m_startPos;              // +0x578 .. +0x583
    float m_sandbagX;              // +0x584
    float m_prevSandbagX;          // +0x588
    float m_totalDist;             // +0x58c
    float m_loopFactor;            // +0x590
    int m_scoreDist[6];            // +0x594 .. +0x5ab
    float m_displayDist;           // +0x5ac
    float m_displayDistCopy;       // +0x5b0
    float m_bestScore1P;           // +0x5b4
    float m_bestScoreCoop;         // +0x5b8
    float m_bestScoreMulti;        // +0x5bc
    u8 m_barrierState;             // +0x5c0
    char _pad5c1[3];
    float m_barrierHp;             // +0x5c4
    u32 m_sandbagTaskId;           // +0x5c8
    u32 m_batTaskId;               // +0x5cc
    float m_sandbagVelX;           // +0x5d0
    u8 m_isHit;                    // +0x5d4
    u8 m_unk5d5;                   // +0x5d5
    u8 m_unk5d6;                   // +0x5d6
    char _pad5d7;
    Vec3f m_camEye;                // +0x5d8 .. +0x5e3
    Vec3f m_camTarget;             // +0x5e4 .. +0x5ef
    char _5f0[0x80];               // +0x5f0 .. +0x66f
    char _670[0x80];               // +0x670 .. +0x6ef
    char _6f0[0x80];               // +0x6f0 .. +0x76f
    char _770[0x80];               // +0x770 .. +0x7ef
    int m_sndHandle[6];            // +0x7f0 .. +0x807
    void* m_workTask;              // +0x808
    void* m_workData;              // +0x80c

public:
    stHomerun();
    virtual ~stHomerun();
    virtual void createObj();
    virtual bool loading();
    virtual void update(float deltaFrame);
    virtual GXColor getFinalTechniqColor() { return nw4r::ut::Color(0x14000496); }
    virtual bool isBamperVector() { return true; }

    void createBgObj(int index);
    void createLoopObj(int index);
    void createScoreObj(int index);
    void createNumberObj(int index);
    void createBarrierObj(int index);
    void createFloorObjs();
    void createFloorObj(int index, int colorIndex);
    void updateSound();
    void updateDistance();
    void updateLoopPos();
    void updateCamera();

    static stHomerun* create();
    static stClassInfoImpl<Stages::HomeRunContest, stHomerun> bss_loc_14;
};
static_assert(sizeof(stHomerun) == 0x810, "Class is wrong size!");
