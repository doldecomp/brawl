#include <em/em_archive.h>
#include <em/em_info.h>
#include <so/so_archive_db.h>
#include <types.h>

emArchive::emArchive(gfArchive* param, gfArchive* brres, gfArchive* enmCommon, gfArchive* primFaceBrres, EnemyKind enemyKind) :
    enmCommonResourceId(0xFFFF),
    brresResourceId(0xFFFF),
    paramResourceId(0xFFFF),
    weaponResourceId(0xFFFF),
    faceTexBrresResourceId(0xFFFF),
    extendBrresResourceId(0xFFFF) {
    paramResourceId = soArchiveDb::getManager(1)->addNoManageArchive(param);
    brresResourceId = soArchiveDb::getManager(1)->addNoManageArchive(brres);
    enmCommonResourceId = soArchiveDb::getManager(1)->addNoManageArchive(enmCommon);
    weaponResourceId = faceTexBrresResourceId = brresResourceId;
    if (emInfo::getInstance()->isPrimKind(enemyKind) == true) {
        extendBrresResourceId = soArchiveDb::getManager(1)->addNoManageArchive(primFaceBrres);
    }
}

emArchive::~emArchive() {
    unloadFiles();
}

bool emArchive::checkLoadFiles() const {
    if (paramResourceId != 0xFFFF) {
        utArchiveManager* manager = soArchiveDb::getManager(1);
        if (!manager->getLoadResult(paramResourceId, nullptr)) {
            return false;
        }
    }
    if (brresResourceId != 0xFFFF) {
        utArchiveManager* manager = soArchiveDb::getManager(1);
        if (!manager->getLoadResult(brresResourceId, nullptr)) {
            return false;
        }
    }
    if (enmCommonResourceId != 0xFFFF) {
        utArchiveManager* manager = soArchiveDb::getManager(1);
        if (!manager->getLoadResult(enmCommonResourceId, nullptr)) {
            return false;
        }
    }
    if (extendBrresResourceId != 0xFFFF) {
        utArchiveManager* manager = soArchiveDb::getManager(1);
        if (!manager->getLoadResult(extendBrresResourceId, nullptr)) {
            return false;
        }
    }
    return true;
}

void emArchive::unloadFiles() const {
    if (paramResourceId != 0xFFFF) {
        utArchiveManager* manager = soArchiveDb::getManager(1);
        manager->unload(paramResourceId);
    }
    if (brresResourceId != 0xFFFF) {
        utArchiveManager* manager = soArchiveDb::getManager(1);
        manager->unload(brresResourceId);
    }
    if (enmCommonResourceId != 0xFFFF) {
        utArchiveManager* manager = soArchiveDb::getManager(1);
        manager->unload(enmCommonResourceId);
    }
    if (extendBrresResourceId != 0xFFFF) {
        utArchiveManager* manager = soArchiveDb::getManager(1);
        manager->unload(extendBrresResourceId);
    }
}

u32 emArchive::getWeaponResourceID() const {
    return weaponResourceId;
}
