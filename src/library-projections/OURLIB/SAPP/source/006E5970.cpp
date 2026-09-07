#include "st/generated.hpp"
// LIBRARY_OURLIB_SAPP; reference only
#line 1 "recovery/ST.exe/libraries/OURLIB/SAPP/breakpoint_view/machine/functions/006E5970/decomp.c"

/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   SystemClassTy::SendMessage

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __thiscall st::fn_006E5970(SystemClassTy *this,uint param_1,int param_2,int param_3)

{
  StartSystemTy *pSVar1;
  int iVar2;
  DArrayTy *pDVar3;
  int iVar4;
  void *pvVar5;
  byte *pbVar6;
  AnonPointee_StartSystemTy_000C **ppAVar7;
  uint uVar8;
  InternalExceptionFrame local_a8;
  InternalExceptionFrame local_64;
  AnonPointee_StartSystemTy_000C **local_20;
  int local_1c;
  int local_18;
  uint local_14;
  undefined4 *local_10;
  StartSystemTy *local_c;
  int local_8;

  local_8 = -1;
  local_64.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_64;
  local_c = (StartSystemTy *)this;
  iVar2 = st::fn_0072D7F0(local_64.jumpBuffer,0);
  pSVar1 = local_c;
  if (iVar2 != 0) {
    g_currentExceptionFrame = local_64.previous;
    iVar4 = st::fn_006AD4D0("E:\\Ourlib\\Sapp.cpp",0x45c,0,iVar2,DAT_007a4ccc,
                               "SystemClassTy::SendMessage Error !");
    if (iVar4 != 0) {
      STLibraryBreakpoint();
    }
    st::fn_006A5E40(iVar2,0,"E:\\Ourlib\\Sapp.cpp",0x45d);
    return iVar2;
  }
  *(uint *)(param_3 + 0xc) = param_1;
  *(int *)(param_3 + 8) = param_2;
  switch(param_1 & 0xffffff) {
  case 0:
    iVar2 = (*local_c->vtable->GetMessage)(local_c,(int *)param_3);
    break;
  case 1:
    iVar2 = (*local_c->field_0018->vtable->vfunc_18)(local_c->field_0018,(STMessage *)param_3);
    break;
  case 2:
    iVar2 = STLibraryWordOutput<undefined4>(&local_10, [&](undefined4 *st_output_word_006E5A06) { return st::fn_006E5360(local_c,param_2,(int *)0x0,st_output_word_006E5A06); });
    if ((iVar2 != 0) ||
       (((*(uint *)(param_3 + 0xc) & 0x80000000) == 0 &&
        (iVar2 = st::fn_006E4D40(pSVar1->field_0018,(RecoveredRecord_006E4D40_7C2E54EF *)pSVar1),
        iVar2 != 1)))) goto cf_common_exit_006E5BC2;
    iVar2 = (**(code **)*local_10)(param_3);
    break;
  case 3:
    local_8 = 0;
    iVar2 = st::fn_006E4D40(local_c->field_0018,(RecoveredRecord_006E4D40_7C2E54EF *)local_c);
    if (((*(uint *)(param_3 + 0xc) & 0x80000000) != 0) || (local_1c = 0, iVar2 == 1)) {
      local_1c = 1;
    }
    local_a8.previous = g_currentExceptionFrame;
    g_currentExceptionFrame = &local_a8;
    iVar2 = st::fn_0072D7F0(local_a8.jumpBuffer,0);
    pSVar1 = local_c;
    if (iVar2 == 0) {
      ppAVar7 = &local_c->field_000C;
      local_20 = ppAVar7;
      st::fn_006B9910(ppAVar7,(int)&local_18);
      pDVar3 = pSVar1->field_0010;
      local_14 = 0;
      uVar8 = pDVar3->count;
      if (uVar8 != 0) {
        if (uVar8 == 0) {
          pvVar5 = (void *)0x0;
          goto LAB_006e5ace;
        }
        do {
          pvVar5 = (void *)(pDVar3->elementSize * local_14 + (int)pDVar3->data);
LAB_006e5ace:
          if ((*(int *)(*(int *)((int)pvVar5 + 4) + 4) == param_2) && (local_1c != 0)) {
            if (local_14 < uVar8) {
              pvVar5 = (void *)(pDVar3->elementSize * local_14 + (int)pDVar3->data);
            }
            else {
              pvVar5 = (void *)0x0;
            }
            iVar2 = (**(code **)**(undefined4 **)((int)pvVar5 + 4))(param_3);
            if (iVar2 == 0xffff) {
              st::fn_006A5E40
                        (0xffff,g_overwriteContext_007ED77C,"E:\\Ourlib\\Sapp.cpp",0x441);
            }
            pDVar3 = pSVar1->field_0010;
            if (local_14 < pDVar3->count) {
              pbVar6 = (byte *)(pDVar3->elementSize * local_14 + (int)pDVar3->data);
            }
            else {
              pbVar6 = (byte *)0x0;
            }
            ppAVar7 = local_20;
            if ((*pbVar6 & 1) != 0) break;
          }
          local_14 = local_14 + 1;
          uVar8 = pDVar3->count;
          ppAVar7 = local_20;
        } while (local_14 < uVar8);
      }
      st::fn_006B98C0((int *)ppAVar7,&local_18);
      g_currentExceptionFrame = local_a8.previous;
    }
    else {
      g_currentExceptionFrame = local_a8.previous;
      st::fn_006B98C0((int *)&local_c->field_000C,&local_18);
      st::fn_006A5E40(iVar2,0,"E:\\Ourlib\\Sapp.cpp",1099);
    }
  default:
    goto cf_common_exit_006E5BC2;
  case 0xf:
    local_8 = 0;
    iVar2 = (*local_c->vtable->GetMessage)(local_c,(int *)param_3);
    if (iVar2 != 0) {
      local_8 = iVar2;
    }
    iVar2 = st::fn_006E40E0(pSVar1->field_0018,pSVar1->field_0014,param_3);
    if (iVar2 != 0) {
      local_8 = iVar2;
    }
    iVar2 = st::fn_006E5C70((SystemClassTy *)pSVar1,param_3);
    if (iVar2 == 0) goto cf_common_exit_006E5BC2;
  }
  local_8 = iVar2;
cf_common_exit_006E5BC2:
  iVar2 = local_8;
  if (local_8 == 0xffff) {
    st::fn_006A5E40(0xffff,g_overwriteContext_007ED77C,"E:\\Ourlib\\Sapp.cpp",0x45a);
  }
  g_currentExceptionFrame = local_64.previous;
  return iVar2;
}
