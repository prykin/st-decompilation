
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
  AppClassTy *pAVar3;
  int iVar4;
  int iVar5;
  uint index;
  InternalExceptionFrame local_54;
  undefined1 local_10 [4];
  int *local_c;
  AppClassTy *local_8;

  local_54.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_54;
  local_8 = this;
  iVar4 = Library::MSVCRT::__setjmp3(local_54.jumpBuffer,0);
  pAVar3 = local_8;
  if (iVar4 != 0) {
    g_currentExceptionFrame = local_54.previous;
    iVar5 = ReportDebugMessage(s_E__Ourlib_Sapp_cpp_007ee78c,0xa1,0,iVar4,&DAT_007a4ccc,
                               s_AppClassTy__DeleteObject_Error___007ee83c);
    if (iVar5 != 0) {
      STLibraryBreakpoint();
    }
    RaiseInternalException(iVar4,0,s_E__Ourlib_Sapp_cpp_007ee78c,0xa2);
    return;
  }
  index = ((DArrayTy *)local_8->field_000C)->count - 1;
  iVar4 = DArrayGetElement((DArrayTy *)local_8->field_000C,index,local_10);
  while (-1 < iVar4) {
    if (local_c[2] == param_1) {
      DArrayRemoveAt((DArrayTy *)pAVar3->field_000C,index);
      Library::MSVCRT::thunk_FUN_006a4950(local_c);
      for (puVar1 = (undefined4 *)pAVar3->field_0030; puVar1 != (undefined4 *)0x0;
          puVar1 = (undefined4 *)*puVar1) {
        uVar2 = puVar1[1];
        if ((index <= uVar2) && (uVar2 != 0)) {
          puVar1[1] = uVar2 - 1;
        }
      }
    }
    index = index - 1;
    iVar4 = DArrayGetElement((DArrayTy *)pAVar3->field_000C,index,local_10);
  }
  g_currentExceptionFrame = local_54.previous;
  return;
}
