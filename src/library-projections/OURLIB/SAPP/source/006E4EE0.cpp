#include "st/generated.hpp"
// LIBRARY_OURLIB_SAPP; reference only
#line 1 "recovery/ST.exe/libraries/OURLIB/SAPP/breakpoint_view/machine/functions/006E4EE0/decomp.c"

/* WARNING: Removing unreachable block (ram,0x006e4efb) */
/* Statically linked library function [OURLIB_SAPP].
   Evidence: inferred static helper between nearest exact source anchors: e:\ourlib\sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __fastcall st::fn_006E4EE0(int *param_1)

{
  int iVar3;
  int local_EAX_32;
  int iVar1;
  int iVar2;
  int iVar4;
  RecoveredRecord_006E3DB0_0F66DDCF *pRVar5;
  bool bVar6;

  iVar4 = param_1[0xb];
  iVar3 = *(int *)(iVar4 + 0xc);
  do {
    if (iVar3 == 0) {
LAB_006e4f26:
      iVar1 = st::fn_006E4D70((AppClassTy *)param_1,param_1[4]);
      if (iVar1 != 0) {
        param_1[7] = 1;
        return iVar1;
      }
      iVar4 = param_1[10];
      bVar6 = *(int *)(iVar4 + 0xc) == 0;
      if (!bVar6) {
        do {
          if (bVar6) {
            pRVar5 = (RecoveredRecord_006E3DB0_0F66DDCF *)0x0;
          }
          else {
            pRVar5 = *(RecoveredRecord_006E3DB0_0F66DDCF **)(iVar4 + 0x1c);
          }
          iVar2 = st::fn_006E3DB0((AppClassTy *)param_1,pRVar5);
          if (iVar2 == 0xffff) {
            param_1[7] = 1;
            return 0xffff;
          }
          st::fn_006B0C70((DArrayTy *)param_1[10],0);
          iVar4 = param_1[10];
          bVar6 = *(int *)(iVar4 + 0xc) == 0;
        } while (!bVar6);
        if (iVar2 != 0) {
          return iVar2;
        }
      }
      iVar4 = (**(code **)(*param_1 + 0x14))();
      if (iVar4 != 0) {
        param_1[7] = 1;
        return iVar4;
      }
      return 0;
    }
    local_EAX_32 = st::fn_006E3DB0((AppClassTy *)param_1,
                                *(RecoveredRecord_006E3DB0_0F66DDCF **)(iVar4 + 0x1c));
    if (local_EAX_32 == 0xffff) {
      param_1[7] = 1;
      goto LAB_006e4f26;
    }
    st::fn_006B0C70((DArrayTy *)param_1[0xb],0);
    iVar4 = param_1[0xb];
    iVar3 = *(int *)(iVar4 + 0xc);
  } while( true );
}
