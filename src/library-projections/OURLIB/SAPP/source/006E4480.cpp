#include "st/generated.hpp"
// LIBRARY_OURLIB_SAPP; reference only
#line 1 "recovery/ST.exe/libraries/OURLIB/SAPP/breakpoint_view/machine/functions/006E4480/decomp.c"

/* Statically linked library function [OURLIB_SAPP].
   Evidence: inferred static helper between nearest exact source anchors: e:\ourlib\sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

int __stdcall st::fn_006E4480(AnonShape_006E4480_50BB219F *param_1,int param_2)

{
  DArrayTy *pDVar1;
  uint uVar2;
  int iVar3;
  AnonShape_006E4480_50BB219F *pAVar4;

  iVar3 = 0;
  if (param_1->field_0008 != (DArrayTy *)0x0) {
    param_1->field_0008->iteratorIndex = 0;
    do {
      pDVar1 = param_1->field_0008;
      uVar2 = pDVar1->iteratorIndex;
      if (pDVar1->count <= uVar2) {
        return 0;
      }
      pAVar4 = (AnonShape_006E4480_50BB219F *)(pDVar1->elementSize * uVar2 + (int)pDVar1->data);
      pDVar1->iteratorIndex = uVar2 + 1;
      if (pAVar4 == (AnonShape_006E4480_50BB219F *)0x0) {
        return 0;
      }
      if (*(int *)(STLibraryRead<int, 0x4>(*pAVar4) + 0x14) == param_2) {
        return STLibraryRead<int, 0x4>(*pAVar4);
      }
      iVar3 = st::fn_006E4480(pAVar4,param_2);
    } while (iVar3 == 0);
  }
  return iVar3;
}
