#pragma once

#include <gr/gr_yakumono.h>

class grBattleFieldS : public grYakumono {
public:
    grBattleFieldS(const char* taskName) : grYakumono(taskName) { }
    virtual ~grBattleFieldS();

    static grBattleFieldS* create(int mdlIndex, const char* tgtNodeName, const char* taskName);
};
