#include "st/generated.hpp"
// LIBRARY_OURLIB_SAPP; reference only
#line 1 "decomp/ST.exe/libraries/OURLIB/SAPP/functions/006E3970/decomp.c"

/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   AppClassTy::DeleteObject

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

void __thiscall st::fn_006E3970(AppClassTy *this,int param_1)

{
  undefined4 *puVar1;
  uint uVar2;
  code *pcVar3;
  AppClassTy *pAVar4;
  int iVar5;
  int iVar6;
  uint index;
  InternalExceptionFrame local_54;
  undefined1 local_10 [4];
  int *local_c;
  AppClassTy *local_8;

  local_54.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_54;
  local_8 = this;
  iVar5 = st::fn_0072D7F0(local_54.jumpBuffer,0);
  pAVar4 = local_8;
  if (iVar5 == 0) {
    index = ((DArrayTy *)local_8->field_000C)->count - 1;
    iVar5 = st::fn_006ACC70((DArrayTy *)local_8->field_000C,index,local_10);
    while (-1 < iVar5) {
      if (local_c[2] == param_1) {
        st::fn_006B0C70((DArrayTy *)pAVar4->field_000C,index);
        st::fn_00405D8A(local_c);
        for (puVar1 = (undefined4 *)pAVar4->field_0030; puVar1 != (undefined4 *)0x0;
            puVar1 = (undefined4 *)*puVar1) {
          uVar2 = puVar1[1];
          if ((index <= uVar2) && (uVar2 != 0)) {
            puVar1[1] = uVar2 - 1;
          }
        }
      }
      index = index - 1;
      iVar5 = st::fn_006ACC70((DArrayTy *)pAVar4->field_000C,index,local_10);
    }
    g_currentExceptionFrame = local_54.previous;
    return;
  }
  g_currentExceptionFrame = local_54.previous;
  iVar6 = st::fn_006AD4D0("E:\\Ourlib\\Sapp.cpp",0xa1,0,iVar5,&DAT_007a4ccc,
                             "AppClassTy::DeleteObject Error !");
  if (iVar6 == 0) {
    st::fn_006A5E40(iVar5,0,"E:\\Ourlib\\Sapp.cpp",0xa2);
    return;
  }
  pcVar3 = (code *)swi(3);
  (*pcVar3)();
  return;
}
