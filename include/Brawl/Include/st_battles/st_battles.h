#pragma once

#include <gm/gm_lib.h>
#include <memory.h>
#include <nw4r/ut/ut_Color.h>
#include <st/st_class_info.h>
#include <st/st_melee.h>
#include <types.h>

template<typename T>
class stClassInfoImpl<Stages::BattleFieldS, T> : public stClassInfo {
public:
    stClassInfoImpl() : stClassInfo() {
        setClassInfo(Stages::BattleFieldS, this);
    }

    virtual ~stClassInfoImpl() {
        setClassInfo(Stages::BattleFieldS, 0);
    }

    virtual T* create() {
        return T::create();
    }

    virtual void preload() { }
};

class stBattleFieldS : public stMelee {
public:
    stBattleFieldS();
    virtual ~stBattleFieldS();
    virtual void createObj();
    virtual bool loading();
    virtual void update(float deltaFrame);
    virtual GXColor getFinalTechniqColor() { return nw4r::ut::Color(0x14000496); }
    virtual bool isBamperVector() { return true; }

    static stBattleFieldS* create();
    static stClassInfoImpl<Stages::BattleFieldS, stBattleFieldS> bss_loc_14;
};
