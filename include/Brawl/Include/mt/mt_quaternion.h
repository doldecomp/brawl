#pragma once

#include <StaticAssert.h>
#include <mt/mt_vector.h>
#include <nw4r/math/math_types.h>
#include <types.h>

class Quat : public nw4r::math::QUAT {
public:
    Quat() { }
    Quat(float x, float y, float z, float w) : QUAT(x, y, z, w) { }

    void set(const Vec3f* axis, float angle);
    void mul(const Quat* mulQuat, Quat* outQuat) const;
    void rot(const Vec3f* vec, Vec3f* outVec) const;
};
static_assert(sizeof(Quat) == 16, "Class is wrong size!");
