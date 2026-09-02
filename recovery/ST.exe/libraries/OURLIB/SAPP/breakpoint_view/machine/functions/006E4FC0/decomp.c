
/* Recovered from embedded debug metadata:
   E:\Ourlib\Sapp.cpp
   AppClassTy::RunApp

   Statically linked library function [OURLIB_SAPP].
   Evidence: E:\Ourlib\Sapp.cpp
   Implementation is intentionally excluded from the LLM decompilation corpus. */

WPARAM __thiscall AppClassTy::RunApp(AppClassTy *this)

{
  AppClassTy *this_00;
  WPARAM errorCode;
  BOOL BVar1;
  DWORD DVar2;
  int iVar3;
  InternalExceptionFrame local_6c;
  tagMSG local_28;
  AppClassTy *local_c;
  int local_8;

  local_8 = 0;
  local_6c.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_6c;
  local_c = this;
  errorCode = Library::MSVCRT::__setjmp3(local_6c.jumpBuffer,0);
  this_00 = local_c;
  if (errorCode != 0) {
    g_currentExceptionFrame = local_6c.previous;
    iVar3 = ReportDebugMessage(s_E__Ourlib_Sapp_cpp_007ee78c,0x336,0,errorCode,&DAT_007a4ccc,
                               s_AppClassTy__RunApp_Error___007eea60);
    if (iVar3 != 0) {
      STLibraryBreakpoint();
    }
    (*local_c->vtable->vfunc_08)(local_c);
    RaiseInternalException(errorCode,0,s_E__Ourlib_Sapp_cpp_007ee78c,0x338);
    return errorCode;
  }
  while (local_8 == 0) {
    BVar1 = PeekMessageA(&local_28,(HWND)0x0,0,0,1);
    if (BVar1 == 0) {
      if ((DAT_00856d7c == 0) || (DAT_00856d74 != 0)) {
        GetAsyncKeyState(0x13);
        if (this_00->field_0020 == 0) {
          DVar2 = timeGetTime();
          iVar3 = (this_00->field_0034 - DVar2) + *(int *)&this_00->field_0x18;
          if ((0 < iVar3) && (*(int *)(this_00->field_002C + 0xc) == 0)) {
            (*this_00->vtable->vfunc_10)((short)iVar3);
          }
          if ((-1 < iVar3) || (iVar3 <= -((int)this_00->field_0034 / 2))) {
            iVar3 = 0;
          }
          DVar2 = timeGetTime();
          *(DWORD *)&this_00->field_0x18 = DVar2 + iVar3;
          local_28.wParam = Library::Ourlib::SAPP::FUN_006e4ee0((int *)this_00);
        }
      }
      else {
        WaitMessage();
      }
    }
    else {
      if (local_28.message == 0x12) {
        local_8 = 1;
      }
      TranslateMessage(&local_28);
      DispatchMessageA(&local_28);
    }
    if (this_00->field_001C != 0) {
      (*this_00->vtable->DoneApp)(this_00);
      PostQuitMessage(0);
      this_00->field_001C = 0;
      this_00->field_0020 = 1;
    }
  }
  g_currentExceptionFrame = local_6c.previous;
  return local_28.wParam;
}
