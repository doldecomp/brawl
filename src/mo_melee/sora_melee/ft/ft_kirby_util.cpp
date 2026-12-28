#include <ft/ft_kirby_copy_ability_id_converter.h>
#include <so/so_module_accesser.h>
#include <so/so_value_accesser.h>
#include <types.h>

float soModuleAccesser::getConstantFloatKirby(u32 id) {
    u32 convId = g_ftKirbyCopyAbilityIdConverter.convOrigToCorrectId(1, id, this, 0);
    return soValueAccesser::getConstantFloat(this, convId, 0);
}

int soModuleAccesser::getConstantIntKirby(u32 id) {
    u32 convId = g_ftKirbyCopyAbilityIdConverter.convOrigToCorrectId(1, id, this, 0);
    return soValueAccesser::getConstantInt(this, convId, 0);
}
