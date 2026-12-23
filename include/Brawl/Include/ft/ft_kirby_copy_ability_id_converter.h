#pragma once

#include <so/so_module_accesser.h>
#include <types.h>

class ftKirbyCopyAbilityIdConverter {
public:
    u32 convOrigToCorrectId(s32, u32, soModuleAccesser*, u32);
};

extern ftKirbyCopyAbilityIdConverter g_ftKirbyCopyAbilityIdConverter;
