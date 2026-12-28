#pragma once

#include <StaticAssert.h>
#include <mt/mt_vector.h>
#include <st/st_class_info.h>
#include <st/st_melee.h>
#include <types.h>

template <typename T>
class stClassInfoImpl<Stages::BattleField, T> : public stClassInfo {
public:
    stClassInfoImpl() : stClassInfo() {
        setClassInfo(Stages::BattleField, this);
    }

    virtual ~stClassInfoImpl() {
        setClassInfo(Stages::BattleField, 0);
    }

    virtual T* create() {
        return T::create();
    }

    virtual void preload() { }
};

class stBattleField : public stMelee {
protected:
    Vec3f m_kumiteEnemyPos[5];
    Vec3f m_kumiteBossPos[4];
    Vec3f m_kumiteFighterPos[2];

public:
    stBattleField();
    virtual ~stBattleField();
    virtual void createObj();
    virtual bool loading();
    virtual void update(float deltaFrame);
    virtual void getFighterStartPos(Vec3f* startPos, int fighterIndex);

    static stBattleField* create();
    static stClassInfoImpl<Stages::BattleField, stBattleField> bss_loc_14;
};
static_assert(sizeof(stBattleField) == 0x25C, "Class is wrong size!");
