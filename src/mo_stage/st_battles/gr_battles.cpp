#include <st_battles/gr_battles.h>
#include <memory.h>

grBattleFieldS* grBattleFieldS::create(int mdlIndex, const char* tgtNodeName, const char* taskName) {
    grBattleFieldS* ground = new (Heaps::StageInstance) grBattleFieldS(taskName);
    if (ground) {
        ground->setupMelee();
        ground->setMdlIndex(mdlIndex);
        ground->setTgtNode(tgtNodeName);
    }
    return ground;
}

grBattleFieldS::~grBattleFieldS() { }
