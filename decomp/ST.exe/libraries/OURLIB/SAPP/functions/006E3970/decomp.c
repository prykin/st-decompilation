
/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   AppClassTy::DeleteObject

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

void __thiscall AppClassTy::DeleteObject(AppClassTy *this,int param_1)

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
  iVar5 = Library::MSVCRT::__setjmp3(local_54.jumpBuffer,0);
  pAVar4 = local_8;
  if (iVar5 == 0) {
    index = ((DArrayTy *)local_8->field_000C)->count - 1;
    iVar5 = DArrayGetElement((DArrayTy *)local_8->field_000C,index,local_10);
    while (-1 < iVar5) {
      if (local_c[2] == param_1) {
        DArrayRemoveAt((DArrayTy *)pAVar4->field_000C,index);
        Library::MSVCRT::thunk_FUN_006a4950(local_c);
        for (puVar1 = (undefined4 *)pAVar4->field_0030; puVar1 != (undefined4 *)0x0;
            puVar1 = (undefined4 *)*puVar1) {
          uVar2 = puVar1[1];
          if ((index <= uVar2) && (uVar2 != 0)) {
            puVar1[1] = uVar2 - 1;
          }
        }
      }
      index = index - 1;
      iVar5 = DArrayGetElement((DArrayTy *)pAVar4->field_000C,index,local_10);
    }
    g_currentExceptionFrame = local_54.previous;
    return;
  }
  g_currentExceptionFrame = local_54.previous;
  iVar6 = ReportDebugMessage(s_E__Ourlib_Sapp_cpp_007ee78c,0xa1,0,iVar5,&DAT_007a4ccc,
                             s_AppClassTy__DeleteObject_Error___007ee83c);
  if (iVar6 == 0) {
    RaiseInternalException(iVar5,0,s_E__Ourlib_Sapp_cpp_007ee78c,0xa2);
    return;
  }
  pcVar3 = (code *)swi(3);
  (*pcVar3)();
  return;
}
