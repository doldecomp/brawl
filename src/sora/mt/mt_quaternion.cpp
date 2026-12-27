#include <math.h>
#include <mt/mt_quaternion.h>
#include <mt/mt_vector.h>
#include <nw4r/math/math_types.h>
#include <types.h>

void Quat::set(const Vec3f* axis, float angle) {
    float s = sinf(0.5f * angle);
    float c = cosf(0.5f * angle);
    Vec3f v;
    v.normalize(axis);
    this->x = v.m_x * s;
    this->y = v.m_y * s;
    this->z = v.m_z * s;
    this->w = c;
}

void Quat::mul(register const Quat* mulQuat, register Quat* outQuat) const {
#ifdef MATCHING
    register const Quat* quat = this;
    asm {
        psq_l      f2, 0x0(quat), 0, 0
        psq_l      f4, 0x0(mulQuat), 0, 0
        psq_l      f3, 0x8(quat), 0, 0
        psq_l      f5, 0x8(mulQuat), 0, 0
        ps_muls1   f11, f4, f2
        ps_muls1   f6, f4, f3
        ps_muls1   f7, f5, f3
        ps_muls1   f10, f5, f2
        ps_muls0   f8, f5, f2
        ps_muls0   f12, f4, f3
        ps_muls0   f9, f4, f2
        ps_muls0   f13, f5, f3
        ps_add     f10, f6, f10
        ps_sub     f11, f7, f11
        ps_sub     f12, f8, f12
        ps_merge10 f4, f10, f10
        ps_add     f13, f9, f13
        ps_merge10 f5, f11, f11
        ps_sum0    f2, f10, f10, f12
        ps_sum0    f3, f11, f11, f13
        ps_sub     f4, f4, f12
        ps_sub     f5, f5, f13
        psq_st     f2, 0x0(outQuat), 1, 0
        psq_st     f3, 0x8(outQuat), 1, 0
        psq_st     f4, 0x4(outQuat), 1, 0
        psq_st     f5, 0xc(outQuat), 1, 0
    }
#else
    Quat tmp;
    tmp.x = w * mulQuat->x + x * mulQuat->w + y * mulQuat->z - z * mulQuat->y;
    tmp.y = w * mulQuat->y - x * mulQuat->z + y * mulQuat->w + z * mulQuat->x;
    tmp.z = w * mulQuat->z + x * mulQuat->y - y * mulQuat->x + z * mulQuat->w;
    tmp.w = w * mulQuat->w - x * mulQuat->x - y * mulQuat->y - z * mulQuat->z;
    *outQuat = tmp;
#endif
}

void Quat::rot(const Vec3f* vec, Vec3f* outVec) const {
    Quat conj;
    conj.x = -x;
    conj.y = -y;
    conj.z = -z;
    conj.w = w;
    Quat vq(vec->m_x, vec->m_y, vec->m_z, 0.0f);
    Quat res;
    mul(&vq, &res);
    res.mul(&conj, &res);
    outVec->set(res.x, res.y, res.z);
}
