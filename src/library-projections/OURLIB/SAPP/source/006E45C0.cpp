#include "st/generated.hpp"
// LIBRARY_OURLIB_SAPP; reference only
#line 1 "recovery/ST.exe/libraries/OURLIB/SAPP/breakpoint_view/machine/functions/006E45C0/decomp.c"

/* Statically linked library function [OURLIB_SAPP].
   Evidence: inferred static helper between nearest exact source anchors: e:\ourlib\sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

undefined4 __stdcall st::fn_006E45C0(AnonShape_006E45C0_FB272364 *param_1)

{
  DArrayTy *pDVar1;
  uint uVar2;
  AnonShape_006E45C0_FB272364 *pAVar3;

  param_1->field_0008->iteratorIndex = 0;
  while( true ) {
    pDVar1 = param_1->field_0008;
    uVar2 = pDVar1->iteratorIndex;
    if (pDVar1->count <= uVar2) {
      return 0;
    }
    pAVar3 = (AnonShape_006E45C0_FB272364 *)(pDVar1->elementSize * uVar2 + (int)pDVar1->data);
    pDVar1->iteratorIndex = uVar2 + 1;
    if (pAVar3 == (AnonShape_006E45C0_FB272364 *)0x0) break;
    if ((*(int *)pAVar3 != 1) && (*(undefined4 *)pAVar3 = 1, pAVar3->field_0008 != (DArrayTy *)0x0))
    {
      st::fn_006E45C0(pAVar3);
    }
  }
  return 0;
}
