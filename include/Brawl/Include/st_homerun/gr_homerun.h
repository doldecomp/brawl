#pragma once

#include <StaticAssert.h>
#include <gr/gr_yakumono.h>
#include <mt/mt_vector.h>
#include <types.h>

class grHomerun : public grYakumono {
protected:
    u8 m_state;    // +0x150
    float m_timer; // +0x154

public:
    grHomerun(const char* taskName);
    virtual void update(float deltaFrame);
    virtual ~grHomerun();

    virtual void updateEff() { }
    virtual void setType(int type) { }
};
static_assert(sizeof(grHomerun) == 0x158, "Class is wrong size!");

class grHomerunBg : public grHomerun {
protected:
    u8* m_stageStatePtr;       // +0x158
    u32 m_unk15c;              // +0x15c
    float m_unk160;            // +0x160
    float m_unk164;            // +0x164
    u8* m_barrierStatePtr;     // +0x168
    float* m_barrierHpPtr;     // +0x16c
    u32* m_sandbagTaskIdPtr;   // +0x170
    u32* m_batTaskIdPtr;       // +0x174
    float* m_distancePtr;      // +0x178
    u8* m_isHitPtr;            // +0x17c
    void* m_collDataPtr;       // +0x180
    u32 m_unk184;              // +0x184
    u32 m_unk188;              // +0x188
    u32 m_unk18c;              // +0x18c
    u32 m_unk190;              // +0x190
    float m_prevSandbagY;      // +0x194

public:
    grHomerunBg(const char* taskName);
    virtual void update(float deltaFrame);
    virtual ~grHomerunBg();
    virtual void onDamage(int index, soDamage* damage, soDamageAttackerInfo* attackerInfo);

    void setBarrierStatePtr(u8* ptr) { m_barrierStatePtr = ptr; }
    void setBarrierHpPtr(float* ptr) { m_barrierHpPtr = ptr; }
    void setSandbagTaskIdPtr(u32* ptr) { m_sandbagTaskIdPtr = ptr; }
    void setBatTaskIdPtr(u32* ptr) { m_batTaskIdPtr = ptr; }
    void setDistancePtr(float* ptr) { m_distancePtr = ptr; }
    void setIsHitPtr(u8* ptr) { m_isHitPtr = ptr; }
    void setDistanceRatePtr(float* ptr) { m_unk160 = *ptr; }

    static grHomerunBg* create(int mdlIndex, const char* tgtNodeName, const char* taskName);
};
static_assert(sizeof(grHomerunBg) == 0x198, "Class is wrong size!");

class grHomerunLoop : public grHomerun {
protected:
    void* m_loopPosData;       // +0x158
    void* m_loopParamData;     // +0x15c
    void* m_basePosData;       // +0x160
    float* m_camPosPtr;        // +0x164
    int* m_scoreDistPtr;       // +0x168
    float* m_sandbagXPtr;      // +0x16c
    float* m_loopFactorPtr;    // +0x170
    float* m_totalDistPtr;     // +0x174
    u8 m_loopKind;             // +0x178
    char _pad179[3];
    float* m_distRatePtr;      // +0x17c

public:
    grHomerunLoop(const char* taskName);
    virtual ~grHomerunLoop();

    void setLoopPosData(void* data) { m_loopPosData = data; }
    void setLoopParamData(void* data) { m_loopParamData = data; }
    void setBasePosData(void* data) { m_basePosData = data; }
    void setSkyPosData(void* data) { m_loopParamData = data; }
    void setScoreBoardPosData(void* data) { m_basePosData = data; }
    void setStadiumPosData(void* data) { m_camPosPtr = static_cast<float*>(data); }
    void setCamPosPtr(float* ptr) { m_camPosPtr = ptr; }
    void setScoreDistPtr(int* ptr) { m_scoreDistPtr = ptr; }
    void setSandbagXPtr(float* ptr) { m_sandbagXPtr = ptr; }
    void setLoopFactorPtr(float* ptr) { m_loopFactorPtr = ptr; }
    void setLoopKind(u8 kind) { m_loopKind = kind; }
    void setDistRatePtr(float* ptr) { m_distRatePtr = ptr; }
};
static_assert(sizeof(grHomerunLoop) == 0x180, "Class is wrong size!");

class grHomerunLoopStadium : public grHomerunLoop {
protected:
    char _180[0x64]; // +0x180 .. +0x1e4 (6 node pos triplets & indices)

public:
    grHomerunLoopStadium(const char* taskName);
    virtual void update(float deltaFrame);
    virtual ~grHomerunLoopStadium();

    static grHomerunLoopStadium* create(int mdlIndex, const char* tgtNodeName, const char* taskName);
};
static_assert(sizeof(grHomerunLoopStadium) == 0x1e4, "Class is wrong size!");

class grHomerunLoopGround : public grHomerunLoop {
protected:
    char _180[0x34]; // +0x180 .. +0x1b4

public:
    grHomerunLoopGround(const char* taskName);
    virtual void update(float deltaFrame);
    virtual ~grHomerunLoopGround();

    static grHomerunLoopGround* create(int mdlIndex, const char* tgtNodeName, const char* taskName);
};
static_assert(sizeof(grHomerunLoopGround) == 0x1b4, "Class is wrong size!");

class grHomerunLoopSky : public grHomerunLoop {
protected:
    Vec3f m_skyPos; // +0x180

public:
    grHomerunLoopSky(const char* taskName);
    virtual void update(float deltaFrame);
    virtual ~grHomerunLoopSky();

    static grHomerunLoopSky* create(int mdlIndex, const char* tgtNodeName, const char* taskName);
};
static_assert(sizeof(grHomerunLoopSky) == 0x18c, "Class is wrong size!");

class grHomerunLoopFloor : public grHomerunLoop {
protected:
    u8 m_floorIndex; // +0x180
    char _pad181[3];

public:
    grHomerunLoopFloor(const char* taskName);
    virtual void update(float deltaFrame);
    virtual ~grHomerunLoopFloor();

    void setFloorIndex(u8 index) { m_floorIndex = index; }

    static grHomerunLoopFloor* create(int mdlIndex, const char* tgtNodeName, const char* taskName);
};
static_assert(sizeof(grHomerunLoopFloor) == 0x184, "Class is wrong size!");

class grHomerunScore : public grHomerun {
protected:
    Vec3f* m_boardPosPtr;      // +0x158
    Vec3f* m_numberPosPtr;     // +0x15c
    Vec3f* m_camPosPtr;        // +0x160
    Vec3f* m_limitPosPtr;      // +0x164
    int* m_scoreDistPtr;       // +0x168
    float* m_totalDistPtr;     // +0x16c
    float* m_sandbagXPtr;      // +0x170
    float* m_loopFactorPtr;    // +0x174
    u32 m_numNodeIdx[4];       // +0x178 .. +0x184

public:
    grHomerunScore(const char* taskName);
    virtual void update(float deltaFrame);
    virtual ~grHomerunScore();

    static grHomerunScore* create(int mdlIndex, const char* tgtNodeName, const char* taskName);
};
static_assert(sizeof(grHomerunScore) == 0x188, "Class is wrong size!");

class grHomerunNumber : public grHomerun {
protected:
    Vec3f* m_posPtr;           // +0x158
    int* m_scoreDistPtr;       // +0x15c
    int m_cachedScore;         // +0x160
    u8 m_digitKind;            // +0x164 (0x12=1, 0x13=10, 0x14=100, 0x15=1000)
    char _pad165[3];
    char _168[0x28];           // +0x168 .. +0x190

public:
    grHomerunNumber(const char* taskName);
    virtual void update(float deltaFrame);
    virtual ~grHomerunNumber();

    static grHomerunNumber* create(int mdlIndex, const char* tgtNodeName, const char* taskName);
};
static_assert(sizeof(grHomerunNumber) == 0x190, "Class is wrong size!");

class grHomerunBarrier : public grHomerun {
protected:
    u8* m_barrierStatePtr;     // +0x158
    float* m_barrierHpPtr;     // +0x15c
    u8 m_prevState;            // +0x160
    u8 m_nextState;            // +0x161
    char _pad162[2];
    char _164[0x10];           // +0x164 .. +0x173
    float m_animTimer;         // +0x174

public:
    grHomerunBarrier(const char* taskName);
    virtual void update(float deltaFrame);
    virtual ~grHomerunBarrier();

    void setBarrierMotion(int animIndex, int unk, bool loop, float* outDuration);

    static grHomerunBarrier* create(int mdlIndex, const char* tgtNodeName, const char* taskName);
};
static_assert(sizeof(grHomerunBarrier) == 0x178, "Class is wrong size!");
