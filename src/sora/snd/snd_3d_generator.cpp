#include <cstring>
#include <mt/mt_vector.h>
#include <nw4r/math.h>
#include <nw4r/snd/snd_Sound3DActor.h>
#include <snd/snd_3d_generator.h>
#include <snd/snd_system.h>
#include <sr/sr_common.h>
#include <types.h>

snd3DGenerator::snd3DGenerator() {
    sndSystem* sndSys = g_sndSystem;
    m_sndActor = new (Heaps::Sound)
        nw4r::snd::Sound3DActor(sndSys->m_archivePlayer, sndSys->m_3DManager);
    nw4r::math::VEC3 pos(0.0f, 0.0f, 0.0f);
    m_sndActor->SetPosition(pos);
}

snd3DGenerator::~snd3DGenerator() {
    if (m_sndActor) {
        delete m_sndActor;
        m_sndActor = nullptr;
    }
}

static inline bool isFinite(float f) {
    bool res = true;
    u32 i;
#ifdef MATCHING
    __memcpy(&i, &f, 4);
#else
    memcpy(&i, &f, 4);
#endif
    if ((i >> 23 & 0xFF) == 0xFF)
        res = false;
    return res;
}

void snd3DGenerator::setPos(Vec3f* pos) {
    if (m_sndActor) {
        if (!isFinite(pos->m_x) || !isFinite(pos->m_y) || !isFinite(pos->m_z)) {
            pos->m_x = 0.0f;
            pos->m_y = 0.0f;
            pos->m_z = 0.0f;
        }
        m_sndActor->SetPosition(*reinterpret_cast<nw4r::math::VEC3*>(pos));
    }
}

s32 snd3DGenerator::playSE(SndID sndID, int unk, int unk2, int unk4) {
    if (m_sndActor)
        return g_sndSystem->playSE(sndID, m_sndActor, unk, unk2, 0, unk4);
    return g_sndSystem->playSE(sndID, unk, unk2, 0, unk4);
}

s32 snd3DGenerator::prepareSE(SndID p1, s32 p2) {
    sndSystem* sndSys = g_sndSystem;
    if (m_sndActor)
        return sndSys->prepareSE(p1, m_sndActor, p2, -1);
    return sndSys->prepareSE(p1, p2, -1);
}

bool snd3DGenerator::isPreparedSE(s32 handleId) const {
    return g_sndSystem->isPreparedSE(handleId);
}

void snd3DGenerator::startSE(s32 p1, s32 p2) {
    g_sndSystem->startSE(p1, p2, 0);
}

void snd3DGenerator::stopSE(s32 p1, s32 p2) {
    g_sndSystem->stopSE(p1, p2);
}

void snd3DGenerator::stopGroupId(s32 p1, SndID sndID, s32 p3) const {
    g_sndSystem->stopGroupId(p1, sndID, p3);
}

bool snd3DGenerator::isPlay(s32 handleId) const {
    return g_sndSystem->isPlay(handleId);
}
