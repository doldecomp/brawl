#include <st_battle/gr_battle.h>
#include <gf/gf_3d_scene.h>
#include <memory.h>
#include <nw4r/g3d/g3d_resmdl.h>
#include <nw4r/g3d/g3d_scnmdl.h>
#include <nw4r/g3d/res/g3d_resmat.h>

grBattleField* grBattleField::create(int mdlIndex, const char* tgtNodeName, const char* taskName) {
    grBattleField* ground = new (Heaps::StageInstance) grBattleField(taskName);
    if (ground != NULL) {
        ground->setMdlIndex(mdlIndex);
        ground->setTgtNode(tgtNodeName);
    }
    return ground;
}

grBattleField::~grBattleField() { }

void grBattleField::update(float deltaFrame) {
    if (!m_isUpdate) {
        return;
    }

    if (m_shadowMatIdx == 0) {
        nw4r::g3d::ScnMdl* scnMdl = m_sceneModels[0];
        if (scnMdl == NULL) {
            return;
        }
        nw4r::g3d::ResMdl resMdl = scnMdl->GetResMdl();
        if (!resMdl.IsValid()) {
            return;
        }
        u32 numEntries = resMdl.GetResMatNumEntries();
        u32 i;
        for (i = 0; i != numEntries; i++) {
            nw4r::g3d::ResMat resMat = resMdl.GetResMat("MShadow1");
            if (resMat.IsValid()) {
                m_shadowMatIdx = resMat.ptr()->id;
                break;
            }
        }
        if (i == numEntries) {
            m_shadowMatIdx = 0xFF;
        }
    }

    if (m_shadowMatIdx == 0xFF) {
        return;
    }

    float currentFrame = 0.0f;
    if (g_gfSceneRoot->m_anmScnRes != NULL) {
        currentFrame = reinterpret_cast<nw4r::g3d::AnmScn*>(g_gfSceneRoot->m_anmScnRes)->GetFrame();
    }

    float alphaRate;
    if (currentFrame >= 5600.0f && currentFrame <= 6000.0f) {
        alphaRate = (6000.0f - currentFrame) / 400.0f;
        if (alphaRate < 0.0f) {
            alphaRate = 0.0f;
        } else if (alphaRate > 1.0f) {
            alphaRate = 1.0f;
        }
    } else if (currentFrame >= 400.0f && currentFrame <= 5600.0f) {
        alphaRate = 1.0f;
    } else if (currentFrame >= 0.0f && currentFrame <= 400.0f) {
        alphaRate = currentFrame / 400.0f;
        if (alphaRate < 0.0f) {
            alphaRate = 0.0f;
        } else if (alphaRate > 1.0f) {
            alphaRate = 1.0f;
        }
    } else {
        alphaRate = 0.0f;
    }

    nw4r::g3d::ScnMdl* scnMdl = m_sceneModels[0];
    if (scnMdl != NULL) {
        nw4r::g3d::ResMdl resMdl = scnMdl->GetResMdl();
        if (resMdl.IsValid()) {
            nw4r::g3d::ResMat resMat = resMdl.GetResMat(m_shadowMatIdx);
            if (resMat.IsValid()) {
                nw4r::g3d::ScnMdl::CopiedMatAccess matAccess(scnMdl, resMat.ptr()->id);
                nw4r::g3d::ResMatTevColor copyTevColor = matAccess.GetResMatTevColor(false);
                if (copyTevColor.IsValid()) {
                    nw4r::g3d::ResMatTevColor origTevColor = resMat.GetResMatTevColor();
                    if (origTevColor.IsValid()) {
                        GXColor origColor;
                        GXColor copyColor;
                        origTevColor.GXGetTevColor(GX_TEVREG1, &origColor);
                        copyTevColor.GXGetTevColor(GX_TEVREG1, &copyColor);
                        copyColor.a = static_cast<u8>(static_cast<float>(origColor.a) * alphaRate);
                        copyTevColor.GXSetTevColor(GX_TEVREG1, copyColor);
                        copyTevColor.DCStore(false);
                        resMat.DCStore(false);
                    }
                }
            }
        }
    }
}
