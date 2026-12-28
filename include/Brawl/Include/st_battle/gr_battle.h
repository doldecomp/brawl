#pragma once

#include <gr/gr_yakumono.h>

class grBattleField : public grYakumono {
protected:
    u32 m_shadowMatIdx;

public:
    grBattleField(const char* taskName) : grYakumono(taskName) {
        setupMelee();
        m_shadowMatIdx = 0;
    }
    virtual void update(float deltaFrame);
    virtual ~grBattleField();

    static grBattleField* create(int mdlIndex, const char* tgtNodeName, const char* taskName);
};
static_assert(sizeof(grBattleField) == 0x154, "Class is wrong size!");
