#include "st/generated.hpp"
// LIBRARY_OURLIB_SAPP; reference only
#line 1 "decomp/ST.exe/libraries/OURLIB/SAPP/functions/006E3DD0/decomp.c"

/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   AppClassTy::SendMessage

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus.

   [STPrototypeApplier] Propagated parameter 3.
   Evidence: 006E3DB0 -> 006E3DD0 @ 006E3DBF; FUN_006e3db0 parameter param_2 */

int __thiscall
st::fn_006E3DD0
          (AppClassTy *this,uint param_1,int param_2,RecoveredRecord_006E3DB0_0F66DDCF *param_3)

{
  code *pcVar1;
  AppClassTy *pAVar2;
  int iVar3;
  uint uVar4;
  int *piVar5;
  int iVar6;
  byte *pbVar7;
  InternalExceptionFrame local_a4;
  InternalExceptionFrame local_60;
  int *local_1c;
  int local_18;
  uint local_14;
  undefined4 *local_10;
  AppClassTy *local_c;
  int local_8;

  local_8 = -1;
  local_60.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_60;
  local_c = this;
  iVar3 = st::fn_0072D7F0(local_60.jumpBuffer,0);
  pAVar2 = local_c;
  if (iVar3 != 0) {
    g_currentExceptionFrame = local_60.previous;
    iVar6 = st::fn_006AD4D0("E:\\Ourlib\\Sapp.cpp",0x124,0,iVar3,DAT_007a4ccc,
                               "AppClassTy::SendMessage Error !");
    if (iVar6 != 0) {
      pcVar1 = (code *)swi(3);
      iVar3 = (*pcVar1)();
      return iVar3;
    }
    st::fn_006A5E40(iVar3,0,"E:\\Ourlib\\Sapp.cpp",0x125);
    return 0xffff;
  }
  param_3->field_000C = param_1;
  param_3->field_0008 = param_2;
  switch(param_1 & 0xffffff) {
  case 0:
    piVar5 = st::fn_006E45A0(local_c,param_2);
    if ((piVar5 == (int *)0x0) || (((param_1 & 0x80000000) == 0 && (*piVar5 != 1))))
    goto cf_common_exit_006E4031;
    iVar3 = (**(code **)(*(int *)piVar5[1] + 0x20))(param_3);
    break;
  case 1:
    iVar3 = (*local_c->vtable->vfunc_18)(local_c,(STMessage *)param_3);
    break;
  case 2:
    uVar4 = STLibraryWordOutput<undefined4>(&local_10, [&](undefined4 *st_output_word_006E3E49) { return st::fn_006E3A70(local_c,param_2,(int *)0x0,st_output_word_006E3E49); });
    if ((uVar4 != 0) ||
       (((param_3->field_000C & 0x80000000) == 0 &&
        (iVar3 = st::fn_006E4D40(pAVar2,(RecoveredRecord_006E4D40_7C2E54EF *)local_10[3]), iVar3 != 1))
       )) goto cf_common_exit_006E4031;
    iVar3 = (**(code **)*local_10)(param_3);
    break;
  case 3:
    local_8 = 0;
    local_a4.previous = g_currentExceptionFrame;
    g_currentExceptionFrame = &local_a4;
    iVar3 = st::fn_0072D7F0(local_a4.jumpBuffer,0);
    pAVar2 = local_c;
    if (iVar3 == 0) {
      local_1c = STLibraryWordAlias<int>(&local_c->field_0030);
      st::fn_006B9910(STLibraryWordAlias<undefined4>(local_1c),(int)&local_18);
      iVar3 = pAVar2->field_000C;
      local_14 = 0;
      uVar4 = *(uint *)(iVar3 + 0xc);
      if (uVar4 != 0) {
        if (uVar4 == 0) {
          iVar6 = 0;
          goto LAB_006e3ef1;
        }
        do {
          iVar6 = *(int *)(iVar3 + 8) * local_14 + *(int *)(iVar3 + 0x1c);
LAB_006e3ef1:
          if (*(int *)(*(int *)(iVar6 + 4) + 4) == param_2) {
            if ((param_3->field_000C & 0x80000000) == 0) {
              if (local_14 < uVar4) {
                iVar3 = *(int *)(iVar3 + 8) * local_14 + *(int *)(iVar3 + 0x1c);
              }
              else {
                iVar3 = 0;
              }
              iVar3 = st::fn_006E4D40(pAVar2,*(RecoveredRecord_006E4D40_7C2E54EF **)
                                           (*(int *)(iVar3 + 4) + 0xc));
              if (iVar3 != 1) goto LAB_006e3f72;
            }
            iVar3 = pAVar2->field_000C;
            if (local_14 < *(uint *)(iVar3 + 0xc)) {
              iVar3 = *(int *)(iVar3 + 8) * local_14 + *(int *)(iVar3 + 0x1c);
            }
            else {
              iVar3 = 0;
            }
            iVar3 = (**(code **)**(undefined4 **)(iVar3 + 4))(param_3);
            if (iVar3 == 0xffff) {
              local_8 = 0xffff;
              break;
            }
            iVar3 = pAVar2->field_000C;
            if (local_14 < *(uint *)(iVar3 + 0xc)) {
              pbVar7 = (byte *)(*(int *)(iVar3 + 8) * local_14 + *(int *)(iVar3 + 0x1c));
            }
            else {
              pbVar7 = (byte *)0x0;
            }
            if ((*pbVar7 & 1) != 0) break;
          }
LAB_006e3f72:
          iVar3 = pAVar2->field_000C;
          local_14 = local_14 + 1;
          uVar4 = *(uint *)(iVar3 + 0xc);
        } while (local_14 < uVar4);
      }
      st::fn_006B98C0(local_1c,&local_18);
      g_currentExceptionFrame = local_a4.previous;
    }
    else {
      g_currentExceptionFrame = local_a4.previous;
      st::fn_006B98C0(STLibraryWordAlias<int>(&local_c->field_0030),&local_18);
      st::fn_006A5E40(iVar3,0,"E:\\Ourlib\\Sapp.cpp",0x10b);
    }
  default:
    goto cf_common_exit_006E4031;
  case 0xf:
    local_8 = 0;
    iVar3 = (*local_c->vtable->vfunc_18)(local_c,(STMessage *)param_3);
    if (iVar3 != 0) {
      local_8 = iVar3;
    }
    iVar3 = st::fn_006E3BF0(pAVar2,pAVar2->field_0010,(int)param_3);
    if (iVar3 == 0) goto cf_common_exit_006E4031;
  }
  local_8 = iVar3;
cf_common_exit_006E4031:
  iVar3 = local_8;
  if (local_8 == 0xffff) {
    st::fn_006A5E40(0xffff,g_overwriteContext_007ED77C,"E:\\Ourlib\\Sapp.cpp",0x122);
  }
  g_currentExceptionFrame = local_60.previous;
  return iVar3;
}
