#include "st/generated.hpp"
// Generated translation unit: source/recovered/by_address/005D.cpp

// 005D4B40 CreateSettMapM
#line 4 "decomp/ST.exe/functions/005D4B40/decomp.c"
/* [STObjectFactoryApplier] Central object factory for 0x030B (ST_OBJECT_SETT_MAP_M).
   Evidence: registry[44] at 007CA880 stores type 0x030B and executable pointer 00401AFF; allocation
   size 8773 uniquely matches /SettMapMTy; calls base/helper constructor(s) SpriteClassTy; exact
   derived allocation size wins */

SettMapMTy * __cdecl st::fn_005D4B40(void)

{
  SettMapMTy *this;
  int iVar1;
  SettMapMTy_Record_00BC_01FB *pSVar2;
  SpriteClassTy *this_00;
  SettMapMTy_Record_00BC_01FB *pSVar3;
  ushort **ppuVar4;
  uint *puVar5;
  int local_8;


  this = STPointerBoundaryCast<SettMapMTy *>(st::fn_006B04D0(0x2245));
  if (this != nullptr) {

    st::fn_006E5FB0(this);
    this->vtable = reinterpret_cast<SettMapMTyVTable *>(&st_global_0079C018);
    this->field_0018 = 0;
    this->field_005D = 0;
    memset(&this->field_0x1d, 0, 0x20); /* compiler bulk-zero initialization */
    iVar1 = 0;
    memset(&this->field_0x3d, 0, 0x20); /* compiler bulk-zero initialization */
    iVar1 = 0;
    DAT_0080879c = 0;
    this_00 = &this->array_00BC[0].field_00B8;
    local_8 = 0xd;
    do {
      st::fn_00715820(this_00 + -1);
      st::fn_00715820(this_00);
      st::fn_00715820(this_00 + 1);
      this_00 = reinterpret_cast<SpriteClassTy *>(&this_00[3].field_0048);
      local_8 = local_8 + -1;
    } while (local_8 != 0);
    this->vtable = reinterpret_cast<SettMapMTyVTable *>(&st_global_0079C008);
    this->field_0065 = 2;
    this->field_009A = 0;
    memset(&this->field_0x66, 0, 0x34); /* compiler bulk-zero initialization */
    iVar1 = 0;
    local_8 = 0xd;
    pSVar2 = this->array_00BC;
    do {
      pSVar3 = pSVar2;
      for (iVar1 = 9; iVar1 != 0; iVar1 = iVar1 + -1) {
        *(undefined4 *)pSVar3 = 0;
        pSVar3 = reinterpret_cast<SettMapMTy_Record_00BC_01FB *>(reinterpret_cast<byte *>(pSVar3) + 0x4);
      }
      *(undefined2 *)pSVar3 = 0;
      pSVar3->field_0x2 = 0;
      local_8 = local_8 + -1;
      pSVar2 = pSVar2 + 1;
    } while (local_8 != 0);
    st::fn_00715820(reinterpret_cast<SpriteClassTy *>(&this->field_1C6B));
    st::fn_00715820(reinterpret_cast<SpriteClassTy *>(&this->field_1CFC));
    st::fn_00715820(reinterpret_cast<SpriteClassTy *>(&this->field_1D8D));
    this->field_1C5F = 0;
    this->field_1C63 = 0;
    this->field_1E27 = 0;
    this->field_1E2B = nullptr;
    this->field_21E1 = 0;
    this->field_21E2 = 0;
    this->field_21E3 = 0;
    this->field_21E4 = 0;
    this->field_21E5 = 0;
    this->field_21E6 = 0;
    this->field_21E7 = 0;
    memset(&this->field_0x2161, 0, 0x80); /* compiler bulk-zero initialization */
    iVar1 = 0;
    this->field_1E2F = nullptr;
    this->field_1F43 = nullptr;
    this->field_1F3F = nullptr;
    this->field_1F4F = nullptr;
    this->field_1F4B = nullptr;
    this->field_1F84 = nullptr;
    memset(this->field_1F8C, 0, 0x140); /* compiler bulk-zero initialization */
    iVar1 = 0;
    this->field_211D = 0;
    this->field_1F88 = 0;
    puVar5 = this->field_20CC;
    for (iVar1 = 10; iVar1 != 0; iVar1 = iVar1 + -1) {
      *puVar5 = 0xffffffff;
      puVar5 = puVar5 + 1;
    }
    ppuVar4 = &this->field_20F4;
    for (iVar1 = 10; iVar1 != 0; iVar1 = iVar1 + -1) {
      *ppuVar4 = nullptr;
      ppuVar4 = ppuVar4 + 1;
    }
    this->field_1E1E = nullptr;
    this->field_1E22 = 0xffffffff;
    memset(this->field_2125, 0, 0x38); /* compiler bulk-zero initialization */
    iVar1 = 0;
    this->field_215D = 0;
    this->field_21F8 = nullptr;
    this->field_21F4 = nullptr;
    this->field_21F0 = nullptr;
    this->field_21EC = nullptr;
    this->field_21E8 = nullptr;
    this->field_1F80 = 0xffffffff;
    this->field_1C67 = nullptr;
    this->field_1F47 = 0;
    this->field_1F7C = nullptr;
    memset(&this->field_1F60, 0, 0x1c); /* compiler bulk-zero initialization */
    *(undefined4 *)&this->field_0x1f58 = 0;
    this->field_0x1f57 = 1;
    this->field_0x1f5c = 4;
    this->field_0x1f5d = 1;
    this->field_0x1f5e = 1;
    this->field_1F5F = 1;
    this->vtable = &st_global_0079C124;
    this->field_21FC = 0;
    this->field_2200 = 0xffffffff;
    this->field_2204 = nullptr;
    this->field_2211 = 0;
    this->field_2221 = 0;
    this->field_220D = 0;
    this->field_2209 = 0;
    this->field_2225 = 0;
    this->field_221D = 0;
    this->field_2219 = 0;
    this->field_2215 = 0;
    this->field_2226 = nullptr;
    this->field_222A = 0;
    this->field_2208 = 1;
    this->field_222E = 0;
    this->field_222F = nullptr;
    this->field_2237 = nullptr;
    this->field_2243 = 1;
    this->field_2244 = 1;
    this->field_223B = 0;
    this->field_223F = 0;
    return this;
  }
  return nullptr;
}

// 005D77A0 CreateSettMap
#line 4 "decomp/ST.exe/functions/005D77A0/decomp.c"
/* [STObjectFactoryApplier] Central object factory for 0x0306 (ST_OBJECT_SETT_MAP).
   Evidence: registry[43] at 007CA878 stores type 0x0306 and executable pointer 00405745; allocation
   size 8700 uniquely matches /SettMapTy; calls base/helper constructor(s) SpriteClassTy; exact
   derived allocation size wins */

SettMapTy * __cdecl st::fn_005D77A0(void)

{
  SettMapTy *this;
  int iVar1;
  SettMapTy_Record_00BC_01FB *pSVar2;
  SpriteClassTy *this_00;
  SettMapTy_Record_00BC_01FB *pSVar3;
  void **ppvVar5;
  uint *puVar6;
  int local_8;


  this = STPointerBoundaryCast<SettMapTy *>(st::fn_006B04D0(0x21fc));
  if (this != nullptr) {

    st::fn_006E5FB0(this);
    this->vtable = reinterpret_cast<SettMapTyVTable *>(&st_global_0079C018);
    this->field_0018 = 0;
    this->field_005D = 0;
    memset(&this->field_0x1d, 0, 0x20); /* compiler bulk-zero initialization */
    iVar1 = 0;
    memset(&this->field_0x3d, 0, 0x20); /* compiler bulk-zero initialization */
    iVar1 = 0;
    DAT_0080879c = 0;
    this_00 = &this->array_00BC[0].field_00B8;
    local_8 = 0xd;
    do {
      st::fn_00715820(this_00 + -1);
      st::fn_00715820(this_00);
      st::fn_00715820(this_00 + 1);
      this_00 = reinterpret_cast<SpriteClassTy *>(&this_00[3].field_0048);
      local_8 = local_8 + -1;
    } while (local_8 != 0);
    this->vtable = reinterpret_cast<SettMapTyVTable *>(&st_global_0079C008);
    this->field_0065 = 2;
    this->field_009A = 0;
    memset(&this->field_0x66, 0, 0x34); /* compiler bulk-zero initialization */
    iVar1 = 0;
    local_8 = 0xd;
    pSVar2 = this->array_00BC;
    do {
      pSVar3 = pSVar2;
      for (iVar1 = 9; iVar1 != 0; iVar1 = iVar1 + -1) {
        *(undefined4 *)pSVar3 = 0;
        pSVar3 = reinterpret_cast<SettMapTy_Record_00BC_01FB *>(reinterpret_cast<byte *>(pSVar3) + 0x4);
      }
      *(undefined2 *)pSVar3 = 0;
      pSVar3->field_0x2 = 0;
      local_8 = local_8 + -1;
      pSVar2 = pSVar2 + 1;
    } while (local_8 != 0);
    st::fn_00715820(reinterpret_cast<SpriteClassTy *>(&this->field_0x1c6b));
    st::fn_00715820(reinterpret_cast<SpriteClassTy *>(&this->field_0x1cfc));
    st::fn_00715820(reinterpret_cast<SpriteClassTy *>(&this->field_0x1d8d));
    this->field_1C5F = 0;
    this->field_1C63 = 0;
    this->field_1E27 = 0;
    this->field_1E2B = nullptr;
    this->field_21E1 = 0;
    this->field_21E2 = 0;
    this->field_21E3 = 0;
    this->field_21E4 = 0;
    this->field_21E5 = 0;
    this->field_21E6 = 0;
    this->field_21E7 = 0;
    memset(&this->field_0x2161, 0, 0x80); /* compiler bulk-zero initialization */
    iVar1 = 0;
    this->field_1E2F = nullptr;
    this->field_1F43 = nullptr;
    this->field_1F3F = nullptr;
    this->field_1F4F = nullptr;
    this->field_1F4B = 0;
    this->field_1F84 = nullptr;
    memset(this->field_1F8C, 0, 0x140); /* compiler bulk-zero initialization */
    iVar1 = 0;
    this->field_211D = 0;
    this->field_1F88 = 0;
    puVar6 = this->field_20CC;
    for (iVar1 = 10; iVar1 != 0; iVar1 = iVar1 + -1) {
      *puVar6 = 0xffffffff;
      puVar6 = puVar6 + 1;
    }
    ppvVar5 = this->field_20F4;
    for (iVar1 = 10; iVar1 != 0; iVar1 = iVar1 + -1) {
      *ppvVar5 = nullptr;
      ppvVar5 = ppvVar5 + 1;
    }
    this->field_1E1E = 0;
    this->field_1E22 = 0xffffffff;
    memset(this->field_2125, 0, 0x38); /* compiler bulk-zero initialization */
    iVar1 = 0;
    this->field_215D = 0;
    this->field_21F8 = nullptr;
    this->field_21F4 = nullptr;
    this->field_21F0 = nullptr;
    this->field_21EC = nullptr;
    this->field_21E8 = nullptr;
    this->field_1F80 = 0xffffffff;
    this->field_1C67 = 0;
    this->field_1F47 = 0;
    this->field_1F7C = nullptr;
    memset(this->field_1F60, 0, 0x1c); /* compiler bulk-zero initialization */
    this->field_1F58 = 0;
    this->field_1F57 = 1;
    this->field_1F5D = 1;
    this->field_1F5E = 1;
    this->field_1F5F = 1;
    this->field_1F5C = 4;
    this->vtable = &st_global_0079C160;
    return this;
  }
  return nullptr;
}

// 005D9F80 CreateSID
#line 4 "decomp/ST.exe/functions/005D9F80/decomp.c"
/* [STUnclaimedCodeApplier] Exact function entry recovered from thunk_target.
   Evidence: P:007CA89C>0040181B

   [STObjectFactoryApplier] Central object factory for 0x0309 (ST_OBJECT_TYPE_0309).
   Evidence: registry[47] at 007CA898 stores type 0x0309 and executable pointer 0040181B; allocation
   size 7640 has no unique current class-layout match */

SIDTy * __cdecl st::fn_005D9F80(void)

{
  SIDTy *this;
  int iVar1;
  int iVar2;
  SIDTy_Record_00BC_01FB *pSVar3;
  SpriteClassTy *this_00;
  SIDTy_Record_00BC_01FB *pSVar5;


  this = STPointerBoundaryCast<SIDTy *>(st::fn_006B04D0(0x1dd8));
  if (this != nullptr) {

    st::fn_006E5FB0(this);
    this->vtable = reinterpret_cast<SIDTyVTable *>(&st_global_0079C018);
    this->field_0018 = 0;
    this->field_005D = 0;
    memset(&this->field_0x1d, 0, 0x20); /* compiler bulk-zero initialization */
    iVar1 = 0;
    memset(&this->field_0x3d, 0, 0x20); /* compiler bulk-zero initialization */
    DAT_0080879c = 0;
    this_00 = &this->array_00BC[0].field_00B8;
    iVar1 = 0xd;
    do {
      st::fn_00715820(this_00 + -1);
      st::fn_00715820(this_00);
      st::fn_00715820(this_00 + 1);
      this_00 = reinterpret_cast<SpriteClassTy *>(&this_00[3].field_0048);
      iVar1 = iVar1 + -1;
    } while (iVar1 != 0);
    this->vtable = reinterpret_cast<SIDTyVTable *>(&st_global_0079C008);
    this->field_0065 = 2;
    this->field_009A = 0;
    memset(&this->field_0x66, 0, 0x34); /* compiler bulk-zero initialization */
    iVar1 = 0xd;
    pSVar3 = this->array_00BC;
    do {
      pSVar5 = pSVar3;
      for (iVar2 = 9; iVar2 != 0; iVar2 = iVar2 + -1) {
        *(undefined4 *)pSVar5 = 0;
        pSVar5 = reinterpret_cast<SIDTy_Record_00BC_01FB *>(reinterpret_cast<byte *>(pSVar5) + 0x4);
      }
      *(undefined2 *)pSVar5 = 0;
      iVar1 = iVar1 + -1;
      pSVar5->field_0x2 = 0;
      pSVar3 = pSVar3 + 1;
    } while (iVar1 != 0);
    st::fn_00715820(reinterpret_cast<SpriteClassTy *>(&this->array_00BC[0xc].field_01E0));
    st::fn_00715820(reinterpret_cast<SpriteClassTy *>(&this->field_1B01));
    st::fn_00715820(reinterpret_cast<SpriteClassTy *>(&this->field_1B92));
    st::fn_00715820(reinterpret_cast<SpriteClassTy *>(&this->field_1C23));
    this->vtable = &st_global_0079C1AC;
    this->array_00BC[0xc].field_01DF = 0;
    this->field_1AF1 = 0;
    this->field_1AF5 = 0;
    this->field_1AF9[0] = 0;
    this->field_1AF9[1] = 0;
    this->field_1CB8 = nullptr;
    this->field_1CC4 = (HANDLE)0x0;
    this->field_1CCC = nullptr;
    this->field_1CD0 = nullptr;
    this->field_1CC8 = nullptr;
    this->field_1CC0 = nullptr;
    this->field_1CBC = nullptr;
    this->field_1CB4 = 0xffffffff;
    return this;
  }
  return nullptr;
}

// 005DA130 FUN_005da130
#line 4 "decomp/ST.exe/functions/005DA130/decomp.c"
/* [STPrototypeApplier] Propagated parameter 0.
   Evidence: 005DB4F0 -> 005DA130 @ 005DB713

   [STReturnSemanticsApplier] typed_machine_return.
   Evidence: every reachable RET carries one identical concrete 32-bit type from an exact typed
   global load or trusted call return; stores and tests preserve that EAX value; machine CFG audit:
   used=1, ignored=0, unknown=0 */

HDC __cdecl st::fn_005DA130(ushort *param_1,undefined *param_2,BYTE param_3)

{
  char cVar1;
  HDC pHVar2;
  int iVar3;
  uint uVar4;
  uint uVar5;
  char *pcVar6;
  LOGFONTA *pLVar7;
  char *pcVar8;
  CHAR *pCVar9;
  LOGFONTA local_78;
  byte local_3c [56];

  pLVar7 = &local_78;
  for (iVar3 = 0xf; iVar3 != 0; iVar3 = iVar3 + -1) {
    pLVar7->lfHeight = 0;
    pLVar7 = reinterpret_cast<LOGFONTA *>(&pLVar7->lfWidth);
  }
  local_78.lfCharSet = param_3;
  uVar4 = 0xffffffff;
  pcVar6 = st::mutable_c_string("Verdana");
  do {
    pcVar8 = pcVar6;
    if (uVar4 == 0) break;
    uVar4 = uVar4 - 1;
    pcVar8 = pcVar6 + 1;
    cVar1 = *pcVar6;
    pcVar6 = pcVar8;
  } while (cVar1 != '\0');
  uVar4 = ~uVar4;
  local_78.lfHeight = -0x10;
  local_78.lfWidth = 0;
  local_78.lfEscapement = 0;
  local_78.lfOrientation = 0;
  local_78.lfWeight = 400;
  local_78.lfItalic = '\0';
  local_78.lfUnderline = '\0';
  local_78.lfStrikeOut = '\0';
  local_78.lfOutPrecision = '\x03';
  local_78.lfClipPrecision = '\x02';
  local_78.lfQuality = '\x01';
  local_78.lfPitchAndFamily = '\"';
  local_3c[0x20] = 0;
  pcVar6 = pcVar8 + -uVar4;
  pCVar9 = local_78.lfFaceName;
  for (uVar5 = uVar4 >> 2; uVar5 != 0; uVar5 = uVar5 - 1) {
    *(undefined4 *)pCVar9 = *(undefined4 *)pcVar6;
    pcVar6 = pcVar6 + 4;
    pCVar9 = pCVar9 + 4;
  }
  local_3c[0x25] = 0xfa;
  local_3c[0x28] = 0xfa;
  local_3c[0x29] = 0xfa;
  local_3c[0x2b] = 0xfb;
  local_3c[0x2c] = 0xfb;
  local_3c[0x2e] = 6;
  local_3c[0x2f] = 6;
  local_3c[0x21] = 0x13;
  for (uVar4 = uVar4 & 3; uVar4 != 0; uVar4 = uVar4 - 1) {
    *pCVar9 = *pcVar6;
    pcVar6 = pcVar6 + 1;
    pCVar9 = pCVar9 + 1;
  }
  local_3c[0x22] = 2;
  local_3c[0x23] = 2;
  local_3c[0x24] = 0x14;
  local_3c[0x26] = 0x16;
  local_3c[0x27] = 0x15;
  local_3c[0x2a] = 0x10;
  local_3c[0x2d] = 0x33;
  local_3c[0x30] = 0xd;
  local_3c[0x31] = 0xfe;
  local_3c[0x32] = 0xfe;
  local_3c[0x33] = 0xe;
  local_3c[0x34] = 0xfe;
  local_3c[0x35] = 0xfe;
  local_3c[0] = 0x27;
  local_3c[1] = 0x28;
  local_3c[2] = 0x29;
  local_3c[3] = 0x2c;
  local_3c[4] = 0x2d;
  local_3c[5] = 0x2e;
  local_3c[6] = 0x41;
  local_3c[7] = 0x42;
  local_3c[8] = 0x43;
  local_3c[9] = 0x44;
  local_3c[10] = 0x45;
  local_3c[0xb] = 0x46;
  local_3c[0xc] = 0x47;
  local_3c[0xd] = 0x48;
  local_3c[0xe] = 0x49;
  local_3c[0xf] = 0x4a;
  local_3c[0x10] = 0x4b;
  local_3c[0x11] = 0x4c;
  local_3c[0x12] = 0x4d;
  local_3c[0x13] = 0x4e;
  local_3c[0x14] = 0x4f;
  local_3c[0x15] = 0x50;
  local_3c[0x16] = 0x51;
  local_3c[0x17] = 0x52;
  local_3c[0x18] = 0x53;
  local_3c[0x19] = 0x54;
  local_3c[0x1a] = 0x55;
  local_3c[0x1b] = 0x56;
  local_3c[0x1c] = 0x57;
  local_3c[0x1d] = 0x58;
  local_3c[0x1e] = 0x59;
  local_3c[0x1f] = 0x5a;
  /* ST_CALLSITE[005DA2A0]: CALL 0x0070d1f0; direct=0070D1F0 ccFntTy::operator_new */
  pHVar2 = st::fn_0070D1F0
                     (0x19d,&local_78,nullptr,local_3c,st::machine_word_boundary_cast<int>(param_1),local_3c + 0x20,7,3,1,1,
                      0x100011c,param_2);
  return pHVar2;
}

// 005DA310 FUN_005da310
#line 4 "decomp/ST.exe/functions/005DA310/decomp.c"
/* [STReturnSemanticsApplier] typed_machine_return.
   Evidence: every reachable RET carries one identical concrete 32-bit type from an exact typed
   global load or trusted call return; stores and tests preserve that EAX value; machine CFG audit:
   used=1, ignored=0, unknown=0 */

HDC __cdecl st::fn_005DA310(int param_1,undefined *param_2,BYTE param_3)

{
  char cVar1;
  HDC pHVar2;
  int iVar3;
  uint uVar4;
  uint uVar5;
  char *pcVar6;
  LOGFONTA *pLVar7;
  char *pcVar8;
  CHAR *pCVar9;
  LOGFONTA local_a4;
  byte local_68 [88];
  byte local_10 [12];

  pLVar7 = &local_a4;
  for (iVar3 = 0xf; iVar3 != 0; iVar3 = iVar3 + -1) {
    pLVar7->lfHeight = 0;
    pLVar7 = reinterpret_cast<LOGFONTA *>(&pLVar7->lfWidth);
  }
  local_a4.lfCharSet = param_3;
  uVar4 = 0xffffffff;
  pcVar6 = st::mutable_c_string("Verdana");
  do {
    pcVar8 = pcVar6;
    if (uVar4 == 0) break;
    uVar4 = uVar4 - 1;
    pcVar8 = pcVar6 + 1;
    cVar1 = *pcVar6;
    pcVar6 = pcVar8;
  } while (cVar1 != '\0');
  uVar4 = ~uVar4;
  local_a4.lfHeight = -0xc;
  local_a4.lfWidth = 0;
  local_a4.lfEscapement = 0;
  local_a4.lfOrientation = 0;
  local_a4.lfWeight = 400;
  local_a4.lfItalic = '\0';
  local_a4.lfUnderline = '\0';
  local_a4.lfStrikeOut = '\0';
  local_a4.lfOutPrecision = '\x03';
  local_a4.lfClipPrecision = '\x02';
  local_a4.lfQuality = '\x01';
  local_a4.lfPitchAndFamily = '\"';
  local_10[0] = 0;
  pcVar6 = pcVar8 + -uVar4;
  pCVar9 = local_a4.lfFaceName;
  for (uVar5 = uVar4 >> 2; uVar5 != 0; uVar5 = uVar5 - 1) {
    *(undefined4 *)pCVar9 = *(undefined4 *)pcVar6;
    pcVar6 = pcVar6 + 4;
    pCVar9 = pCVar9 + 4;
  }
  local_10[1] = 0x14;
  for (uVar4 = uVar4 & 3; uVar4 != 0; uVar4 = uVar4 - 1) {
    *pCVar9 = *pcVar6;
    pcVar6 = pcVar6 + 1;
    pCVar9 = pCVar9 + 1;
  }
  local_10[2] = 0x16;
  local_10[3] = 0xc;
  local_10[4] = 0xe;
  local_10[5] = 0xd;
  local_10[6] = 0xfe;
  local_10[7] = 0xf;
  local_10[8] = 0xfe;
  local_68[0] = 0x20;
  local_68[1] = 0x21;
  local_68[2] = 0x22;
  local_68[3] = 0x23;
  local_68[4] = 0x25;
  local_68[5] = 0x26;
  local_68[6] = 0x27;
  local_68[7] = 0x28;
  local_68[8] = 0x29;
  local_68[9] = 0x2c;
  local_68[10] = 0x2d;
  local_68[0xb] = 0x2e;
  local_68[0xc] = 0x2f;
  local_68[0xd] = 0x30;
  local_68[0xe] = 0x31;
  local_68[0xf] = 0x32;
  local_68[0x10] = 0x33;
  local_68[0x11] = 0x34;
  local_68[0x12] = 0x35;
  local_68[0x13] = 0x36;
  local_68[0x14] = 0x37;
  local_68[0x15] = 0x38;
  local_68[0x16] = 0x39;
  local_68[0x17] = 0x3a;
  local_68[0x18] = 0x3d;
  local_68[0x19] = 0x3e;
  local_68[0x1a] = 0x3f;
  local_68[0x1b] = 0x41;
  local_68[0x1c] = 0x42;
  local_68[0x1d] = 0x43;
  local_68[0x1e] = 0x44;
  local_68[0x1f] = 0x45;
  local_68[0x20] = 0xd;
  local_68[0x42] = 0xd;
  local_68[0x21] = 10;
  local_68[0x43] = 10;
  local_68[0x22] = 0x46;
  local_68[0x23] = 0x47;
  local_68[0x24] = 0x48;
  local_68[0x25] = 0x49;
  local_68[0x26] = 0x4a;
  local_68[0x27] = 0x4b;
  local_68[0x28] = 0x4c;
  local_68[0x29] = 0x4d;
  local_68[0x2a] = 0x4e;
  local_68[0x2b] = 0x4f;
  local_68[0x2c] = 0x50;
  local_68[0x2d] = 0x51;
  local_68[0x2e] = 0x52;
  local_68[0x2f] = 0x53;
  local_68[0x30] = 0x54;
  local_68[0x31] = 0x55;
  local_68[0x32] = 0x56;
  local_68[0x33] = 0x57;
  local_68[0x34] = 0x58;
  local_68[0x35] = 0x59;
  local_68[0x36] = 0x5a;
  local_68[0x37] = 0x5c;
  local_68[0x38] = 0x5f;
  local_68[0x39] = 0x61;
  local_68[0x3a] = 0x62;
  local_68[0x3b] = 99;
  local_68[0x3c] = 100;
  local_68[0x3d] = 0x65;
  local_68[0x3e] = 0x66;
  local_68[0x3f] = 0x67;
  local_68[0x40] = 0x68;
  local_68[0x41] = 0x69;
  local_68[0x44] = 0x6a;
  local_68[0x45] = 0x6b;
  local_68[0x46] = 0x6c;
  local_68[0x47] = 0x6d;
  local_68[0x48] = 0x6e;
  local_68[0x49] = 0x6f;
  local_68[0x4a] = 0x70;
  local_68[0x4b] = 0x71;
  local_68[0x4c] = 0x72;
  local_68[0x4d] = 0x73;
  local_68[0x4e] = 0x74;
  local_68[0x4f] = 0x75;
  local_68[0x50] = 0x76;
  local_68[0x51] = 0x77;
  local_68[0x52] = 0x78;
  local_68[0x53] = 0x79;
  local_68[0x54] = 0x7a;
  local_68[0x55] = 0x7c;
  local_68[0x56] = 0x7e;
  /* ST_CALLSITE[005DA55C]: CALL 0x0070d1f0; direct=0070D1F0 ccFntTy::operator_new */
  pHVar2 = st::fn_0070D1F0
                     (0x19d,&local_a4,nullptr,local_68,param_1,local_10,4,2,1,0,0x20011c,param_2
                     );
  return pHVar2;
}

// 005DA7A0 FUN_005da7a0
#line 4 "decomp/ST.exe/functions/005DA7A0/decomp.c"
undefined4 __stdcall st::fn_005DA7A0(void)

{
  uint *puVar1;
  int *piVar2;
  int iVar4;
  bool bVar5;
  int iVar3;
  int *piVar4;
  char *pcVar6;
  InternalExceptionFrame local_4c;
  StartSystemTy *local_8;

  local_4c.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_4c;

  iVar3 = st::fn_0072D7F0(local_4c.jumpBuffer,0);
  if (iVar3 == 0) {
    puVar1 = &local_8->field_068A;
    if (local_8->field_068A == 0) {

      st::fn_006B62D0(puVar1);
      piVar2 = (int *)*puVar1;
      bVar5 = true;
      if (*piVar2 <= piVar2[1]) {
        piVar4 = st::fn_006BFB50(piVar2,*piVar2 * 0x14 + 0x1c);
        if (piVar4 == nullptr) {
          bVar5 = false;
        }
        else {
          *puVar1 = st::machine_word_boundary_cast<uint>(piVar4);
          *piVar4 = *piVar4 + 1;
        }
      }
      if (bVar5) {
        pcVar6 = st::fn_006B0140(0x254b,g_hINSTANCE_00807618);
        pcVar6 = st::fn_006C8170(pcVar6);
        if (pcVar6 != nullptr) {
          iVar4 = *puVar1;

          st::fn_0072DA70
                    ((RecoveredRecord_006BFE70_3123BCE8 *)(iVar4 + 0x1c),
                     (AnonPointee_TLOBaseTy_0607 *)(iVar4 + 8),STField<int>(iVar4,0x4) * 0x14);
          iVar4 = *puVar1;
          STField<undefined4>(iVar4,0xC) = DAT_007cd700;
          STField<undefined4>(iVar4,0x10) = DAT_007cd704;
          STField<undefined4>(iVar4,0x14) = DAT_007cd708;
          STField<undefined4>(iVar4,0x18) = DAT_007cd70c;
          *(char **)(*puVar1 + 8) = pcVar6;
          *(int *)(*puVar1 + 4) = *(int *)(*puVar1 + 4) + 1;
        }
      }
    }
    g_currentExceptionFrame = local_4c.previous;
    return 0;
  }
  g_currentExceptionFrame = local_4c.previous;
  /* ST_CALLSITE[005DA8AA]: CALL 0x004055f6; direct=004055F6 StartSystemTy::sub_005DA910 */
  st::fn_004055F6(local_8);
  return 0xfffffffa;
}

// 005DA980 FUN_005da980
#line 4 "decomp/ST.exe/functions/005DA980/decomp.c"
/* [STReturnSemanticsApplier] machine_scalar_return.
   Evidence: every reachable RET carries a machine-proven scalar domain; exact negative immediate
   returns establish signed int while zero is a signedness-neutral member of that same domain;
   machine CFG audit: used=2, ignored=0, unknown=0 */

int __stdcall st::fn_005DA980(int param_1)

{
  int iVar1;
  InternalExceptionFrame local_4c;
  int local_8;

  local_4c.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_4c;
  iVar1 = st::fn_0072D7F0(local_4c.jumpBuffer,0);
  if (iVar1 == 0) {
    st::fn_004034F4();
    st::fn_006B6150((uint)DAT_00807362);
    st::fn_006B6350
              (reinterpret_cast<int *>(&g_int_00811764),(char *)(STField<int>(local_8,0x68A) + 0xc + param_1 * 0x14),
               reinterpret_cast<int *>(&DAT_007cd6f0));
    st::fn_006B6500(g_int_00811764,DAT_0080733c);
    g_currentExceptionFrame = local_4c.previous;
    return 0;
  }
  g_currentExceptionFrame = local_4c.previous;
  st::fn_004034F4();
  return -6;
}

// 005DAA60 FUN_005daa60
#line 1 "decomp/ST.exe/functions/005DAA60/decomp.c"

/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=5, used=0, unknown=0),
   and decompilation contains no value return */

void __stdcall st::fn_005DAA60(void)

{
  if (g_int_00811764 != nullptr) {
    st::fn_006B7740(g_int_00811764);
  }
  g_int_00811764 = nullptr;
  return;
}

// 005DAB70 FUN_005dab70
#line 4 "decomp/ST.exe/functions/005DAB70/decomp.c"
/* [STReturnSemanticsApplier] machine_scalar_return.
   Evidence: every reachable RET carries a machine-proven scalar domain; exact negative immediate
   returns establish signed int while zero is a signedness-neutral member of that same domain;
   machine CFG audit: used=2, ignored=0, unknown=0
   [STAbiConsistencyApplier] ecx_context_register target=function:-1: prototype=int __stdcall
   FUN_005dab70(StartSystemTy * context, int param_2, undefined4 param_3) previous_return_type=/int
   Evidence: incoming ECX reaches only unadjusted __thiscall receivers of /StartSystemTy;
   receiver_calls=1; exact RET purge=8 matches declared stack bytes=8; sites=005DABFF ->
   StartSystemTy::GetIP receiver=/StartSystemTy */

int __stdcall st::fn_005DAB70(StartSystemTy *context,int param_2,undefined4 param_3)

{
  StartSystemTy *this;
  int iVar1;
  InternalExceptionFrame local_4c;
  StartSystemTy *local_8;

  local_4c.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_4c;
  local_8 = context;

  iVar1 = st::fn_0072D7F0(local_4c.jumpBuffer,0);
  if (iVar1 == 0) {
    if (g_int_00811764 != nullptr) {
      st::fn_006B76D0(g_int_00811764);
      this = local_8;
      if (DAT_0080877e == '\0') {
        if (local_8->field_068E != 0) {

          st::fn_006B68E0
                    (g_int_00811764,(undefined4 *)(local_8->field_068E + 0xc + param_2 * 0x14));
        }
      }
      else {

        st::fn_006B6750(g_int_00811764,0,param_3,0x20);
      }
      DAT_0080877f = g_int_00811764[0xe];
      /* ST_CALLSITE[005DABFF]: CALL 0x0040330a; direct=0040330A StartSystemTy::GetIP */
      st::fn_0040330A(this);
    }
    g_currentExceptionFrame = local_4c.previous;
    return 0;
  }
  g_currentExceptionFrame = local_4c.previous;
  return -6;
}

// 005DAC60 FUN_005dac60
#line 1 "decomp/ST.exe/functions/005DAC60/decomp.c"

/* [STReturnSemanticsApplier] ignored_eax_void.
   Evidence: all observed direct callers ignore the return register (ignored=6, used=0), and
   decompilation contains no value return */

void __stdcall st::fn_005DAC60(void)

{
  if (g_int_00811764 != nullptr) {
    st::fn_006B76D0(g_int_00811764);
  }
  return;
}

// 005DB010 FUN_005db010
#line 1 "decomp/ST.exe/functions/005DB010/decomp.c"

/* [STReturnSemanticsApplier] leaf_void.
   Evidence: leaf function has RET and never writes EAX/AX/AL/AH */

void __stdcall st::fn_005DB010(void)

{
  return;
}

// 005DB030 FUN_005db030
#line 4 "decomp/ST.exe/functions/005DB030/decomp.c"
/* WARNING: Function: __alloca_probe replaced with injection: alloca_probe */

undefined4 __cdecl st::fn_005DB030(byte *param_1,undefined4 param_2,char param_3)

{
  byte bVar1;
  bool bVar2;
  int iVar4;
  int iVar3;
  cMf32 *this;
  ushort *puVar5;
  uint uVar6;
  byte *pbVar8;
  byte *pbVar9;
  /* ST_PSEUDO[unresolved_register_input]: candidate live-in register: verify boundary, SEH/setjmp ABI, or convention */
  char *in_stack_00000010;
  int local_1e18;
  int local_1e14;
  int local_1e10;
  byte local_47c [260];
  byte local_378 [260];
  byte local_274 [260];
  byte local_170 [260];
  InternalExceptionFrame local_6c;
  byte local_28 [3];
  int local_25;
  byte *local_20;
  int *local_1c;
  char *local_18;
  int local_14;
  int local_10;
  int local_c;
  uint local_8;
  local_8 = 0;
  if (param_3 != '\0') {
    return 0;
  }
  local_1c = &local_1e18;
  local_20 = local_28;
  /* ST_PSEUDO[unresolved_register_input]: candidate live-in register: verify boundary, SEH/setjmp ABI, or convention */
  local_18 = in_stack_00000010;
  local_14 = -0x70fffbfb;
  local_c = -0x70fffdfb;
  local_10 = -0x70fff7fb;
  st::fn_0072E730(param_1,local_378,local_274,local_47c,nullptr);
  st::fn_0072F110
            (reinterpret_cast<char *>(local_170),reinterpret_cast<char *>(local_378),reinterpret_cast<char *>(local_274),reinterpret_cast<char *>(local_47c),nullptr);
  local_6c.previous = g_currentExceptionFrame;
  g_currentExceptionFrame = &local_6c;

  iVar3 = st::fn_0072D7F0(local_6c.jumpBuffer,0);
  if (iVar3 != 0) {
    g_currentExceptionFrame = local_6c.previous;
    return local_8;
  }
  /* ST_CALLSITE[005DB0F3]: CALL 0x006f0ec0; direct=006F0EC0 Library::Ourlib::MF32INT::FUN_006f0ec0; [STCallResultViewApplier] readability_validated; exact direct-call result=pointer:/cMf32; signature=__cdecl;pointer:/cMf32;/uint;pointer:/byte;/int;/uint;/uint */
  this = st::pointer_boundary_cast<cMf32 *>(st::fn_006F0EC0(0x345,local_170,0,0,0));
  puVar5 = st::fn_006F1CE0(this,0,PTR_s_DESCRIPTOR_0079c1d8,reinterpret_cast<int *>(&local_1c),0);
  if ((puVar5 == nullptr) ||
     ((*local_18 == '\x05' &&
      (puVar5 = st::fn_006F1CE0(this,0x80,PTR_s_SAVE_PLAYER_0079c1c8,reinterpret_cast<int *>(&local_20),0),
      puVar5 == nullptr)))) goto cf_common_exit_005DB1E1;
  bVar2 = false;
  if ((local_1e18 == 0) || (local_1e10 != *(int *)(local_18 + 1))) goto switchD_005db168_default;
  switch(*local_18) {
  case '\x02':
    if ((local_1e14 != local_14) && (local_1e14 != local_c)) break;
    goto cf_common_exit_005DB1AB;
  case '\x03':
    iVar4 = local_c;
    goto joined_r0x005db1a9;
  case '\x04':
    iVar4 = local_10;
joined_r0x005db1a9:
    if (local_1e14 == iVar4) {
cf_common_exit_005DB1AB:
      bVar2 = true;
    }
    break;
  case '\x05':
    if (*(int *)(local_18 + 5) == local_25) goto cf_common_exit_005DB1AB;
  }
switchD_005db168_default:
  if (bVar2) {
    uVar6 = 0xffffffff;
    local_8 = 0xffffff90;
    pbVar8 = local_170;
    do {
      pbVar9 = pbVar8;
      if (uVar6 == 0) break;
      uVar6 = uVar6 - 1;
      pbVar9 = pbVar8 + 1;
      bVar1 = *pbVar8;
      pbVar8 = pbVar9;
    } while (bVar1 != 0);
    uVar6 = ~uVar6;
    pbVar8 = pbVar9 + -uVar6;
    pbVar9 = reinterpret_cast<byte *>(&CHAR_00h_0080ed16);
    memmove(pbVar9, pbVar8, uVar6); /* compiler REP MOVS byte copy */
  }
cf_common_exit_005DB1E1:
  st::fn_006F1170(this);
  g_currentExceptionFrame = local_6c.previous;
  return local_8;
}

// 005DDB40 FUN_005ddb40
#line 4 "decomp/ST.exe/functions/005DDB40/decomp.c"
/* [STReturnSemanticsApplier] machine_word_predicate.
   Evidence: every reachable RET is immediately dominated by an exact full-EAX definition of 0 or 1,
   and at least two resolved callers consume the machine word; machine CFG audit: used=3, ignored=0,
   unknown=0 */

int __fastcall st::fn_005DDB40(RecoveredRecordView_005DDB40_9DCD82E5 *param_1)

{
  char cVar1;
  StartSystemTy *pSVar2;
  bool bVar3;
  /* ST_PSEUDO[return_width_artifact]: candidate call-output artifact: verify return width, clobbers, or x87 state */
  undefined3 extraout_var;
  int iVar4;
  uint uVar5;
  uint uVar6;
  DArrayTy *pDVar7;
  char *pcVar8;
  char *pcVar9;
  char local_460 [64];
  char local_420 [1044];
  char *local_c;
  StartSystemTy *local_8;

  if (param_1->field_0686->field_0008 < 1) {
    pcVar8 = nullptr;
  }
  else {
    pcVar8 = (char *)*param_1->field_0686->field_0014;
  }
  local_8 = reinterpret_cast<StartSystemTy *>(param_1);
  bVar3 = st::fn_0040224D(pcVar8);
  /* ST_PSEUDO[return_width_artifact]: candidate call-output artifact: verify return width, clobbers, or x87 state */
  if (CONCAT31(extraout_var,bVar3) == 0) {
    return 0;
  }
  pDVar7 = param_1->field_0696;
  pcVar8 = local_460;
  for (iVar4 = 0x114; iVar4 != 0; iVar4 = iVar4 + -1) {
    pcVar8[0] = '\0';
    pcVar8[1] = '\0';
    pcVar8[2] = '\0';
    pcVar8[3] = '\0';
    pcVar8 = pcVar8 + 4;
  }
  *pcVar8 = '\0';
  iVar4 = 0;
  if (0 < (int)pDVar7->elementSize) {
    do {
      uVar5 = 0xffffffff;
      local_c = local_460;
      pcVar8 = &CHAR_00h_008016a0;
      do {
        pcVar9 = pcVar8;
        if (uVar5 == 0) break;
        uVar5 = uVar5 - 1;
        pcVar9 = pcVar8 + 1;
        cVar1 = *pcVar8;
        pcVar8 = pcVar9;
      } while (cVar1 != '\0');
      uVar5 = ~uVar5;
      pcVar8 = pcVar9 + -uVar5;
      pcVar9 = local_c;
      memmove(pcVar9, pcVar8, uVar5); /* compiler REP MOVS byte copy */
      uVar6 = 0;
      if (iVar4 < (int)pDVar7->elementSize) {
        pcVar8 = *(char **)(pDVar7->growCapacity + iVar4 * 4);
      }
      else {
        pcVar8 = nullptr;
      }
      uVar5 = 0xffffffff;
      do {
        pcVar9 = pcVar8;
        if (uVar5 == 0) break;
        uVar5 = uVar5 - 1;
        pcVar9 = pcVar8 + 1;
        cVar1 = *pcVar8;
        pcVar8 = pcVar9;
      } while (cVar1 != '\0');
      uVar5 = ~uVar5;
      pcVar8 = pcVar9 + -uVar5;
      pcVar9 = local_420;
      for (uVar6 = uVar5 >> 2; uVar6 != 0; uVar6 = uVar6 - 1) {
        *(undefined4 *)pcVar9 = *(undefined4 *)pcVar8;
        pcVar8 = pcVar8 + 4;
        pcVar9 = pcVar9 + 4;
      }
      for (uVar5 = uVar5 & 3; pSVar2 = local_8, uVar5 != 0; uVar5 = uVar5 - 1) {
        *pcVar9 = *pcVar8;
        pcVar8 = pcVar8 + 1;
        pcVar9 = pcVar9 + 1;
      }
      /* ST_CALLSITE[005DDC03]: CALL 0x00402bbc; direct=00402BBC StartSystemTy::AddToChat */
      st::fn_00402BBC(local_8,(int)local_460);
      pDVar7 = pSVar2->field_0696;
      iVar4 = iVar4 + 1;
    } while (iVar4 < (int)pDVar7->elementSize);
  }
  return 1;
}

// 005DE5B0 FUN_005de5b0
#line 4 "decomp/ST.exe/functions/005DE5B0/decomp.c"
void __cdecl st::fn_005DE5B0(UINT param_1,int param_2)

{
  char *pcVar1;
  UINT uType;
  CHAR local_108 [260];

  if (param_2 < 0) {
    pcVar1 = st::fn_006B0140(param_1,g_hINSTANCE_00807618);
    /* ST_CALLSITE[005DE604]: CALL dword ptr [0x0085bde8] */
    st::external_00000080(reinterpret_cast<LPSTR>(local_108),st::mutable_c_string("%s"),pcVar1);
  }
  else {
    pcVar1 = st::fn_006B0140(param_1,g_hINSTANCE_00807618);
    /* ST_CALLSITE[005DE5DD]: CALL dword ptr [0x0085bde8] */
    st::external_00000080(reinterpret_cast<LPSTR>(local_108),st::mutable_c_string("%s\n%d"),pcVar1,param_2);
  }
  uType = 0x10;
  /* ST_CALLSITE[005DE61A]: CALL 0x006b0140; direct=006B0140 LoadResourceString; [STCallResultViewApplier] presentation_only; exact direct-call result=/winnt.h/LPCSTR; source view only; no Ghidra override */
  pcVar1 = st::fn_006B0140(0x2648,g_hINSTANCE_00807618);
  /* ST_CALLSITE[005DE62E]: CALL dword ptr [0x0085bdec] */
  st::external_00000081(HWND_00856d78,reinterpret_cast<LPCSTR>(local_108),reinterpret_cast<LPCSTR>(pcVar1),uType);
  return;
}

// 005DEFE0 FUN_005defe0
#line 4 "decomp/ST.exe/functions/005DEFE0/decomp.c"
/* [STReturnSemanticsApplier] forwarded_call_return.
   Evidence: every reachable RET receives full EAX from a trusted concrete callee with return type
   /WinDef.h/HDC; no intervening CALL or EAX/AX/AL/AH definition exists; machine CFG audit: used=4,
   ignored=0, unknown=0 */

HDC __cdecl st::fn_005DEFE0(int param_1,undefined *param_2,BYTE param_3)

{
  char cVar1;
  HDC pHVar2;
  int iVar3;
  uint uVar4;
  uint uVar5;
  char *pcVar6;
  LOGFONTA *pLVar7;
  char *pcVar8;
  CHAR *pCVar9;
  LOGFONTA local_98;
  byte local_5c [76];
  byte local_10 [12];

  pLVar7 = &local_98;
  for (iVar3 = 0xf; iVar3 != 0; iVar3 = iVar3 + -1) {
    pLVar7->lfHeight = 0;
    pLVar7 = reinterpret_cast<LOGFONTA *>(&pLVar7->lfWidth);
  }
  local_98.lfCharSet = param_3;
  uVar4 = 0xffffffff;
  pcVar6 = st::mutable_c_string("Verdana");
  do {
    pcVar8 = pcVar6;
    if (uVar4 == 0) break;
    uVar4 = uVar4 - 1;
    pcVar8 = pcVar6 + 1;
    cVar1 = *pcVar6;
    pcVar6 = pcVar8;
  } while (cVar1 != '\0');
  uVar4 = ~uVar4;
  local_98.lfHeight = -0x10;
  local_98.lfWidth = 0;
  local_98.lfEscapement = 0;
  local_98.lfOrientation = 0;
  local_98.lfWeight = 400;
  local_98.lfItalic = '\0';
  local_98.lfUnderline = '\0';
  local_98.lfStrikeOut = '\0';
  local_98.lfOutPrecision = '\x03';
  local_98.lfClipPrecision = '\x02';
  local_98.lfQuality = '\x01';
  local_98.lfPitchAndFamily = '\"';
  local_10[0] = 0;
  pcVar6 = pcVar8 + -uVar4;
  pCVar9 = local_98.lfFaceName;
  for (uVar5 = uVar4 >> 2; uVar5 != 0; uVar5 = uVar5 - 1) {
    *(undefined4 *)pCVar9 = *(undefined4 *)pcVar6;
    pcVar6 = pcVar6 + 4;
    pCVar9 = pCVar9 + 4;
  }
  local_10[1] = 0x1b;
  for (uVar4 = uVar4 & 3; uVar4 != 0; uVar4 = uVar4 - 1) {
    *pCVar9 = *pcVar6;
    pcVar6 = pcVar6 + 1;
    pCVar9 = pCVar9 + 1;
  }
  local_10[2] = 0x17;
  local_10[3] = 0x18;
  local_10[4] = 0x16;
  local_10[5] = 0x2f;
  local_10[6] = 0x2b;
  local_10[7] = 0x2c;
  local_10[8] = 0x2a;
  local_10[9] = 0xb;
  local_10[10] = 0xc;
  local_5c[0] = 0x22;
  local_5c[1] = 0x27;
  local_5c[2] = 0x28;
  local_5c[3] = 0x29;
  local_5c[4] = 0x2c;
  local_5c[5] = 0x2d;
  local_5c[6] = 0x2e;
  local_5c[7] = 0x30;
  local_5c[8] = 0x31;
  local_5c[9] = 0x32;
  local_5c[10] = 0x33;
  local_5c[0xb] = 0x34;
  local_5c[0xc] = 0x35;
  local_5c[0xd] = 0x36;
  local_5c[0xe] = 0x37;
  local_5c[0xf] = 0x38;
  local_5c[0x10] = 0x39;
  local_5c[0x11] = 0x41;
  local_5c[0x12] = 0x42;
  local_5c[0x13] = 0x43;
  local_5c[0x14] = 0x44;
  local_5c[0x15] = 0x45;
  local_5c[0x16] = 0x46;
  local_5c[0x17] = 0x47;
  local_5c[0x18] = 0x48;
  local_5c[0x19] = 0x49;
  local_5c[0x1a] = 0x4a;
  local_5c[0x1b] = 0x4b;
  local_5c[0x1c] = 0x4c;
  local_5c[0x1d] = 0x4d;
  local_5c[0x1e] = 0x4e;
  local_5c[0x1f] = 0x4f;
  local_5c[0x20] = 0xd;
  local_5c[0x42] = 0xd;
  local_5c[0x21] = 10;
  local_5c[0x43] = 10;
  local_5c[0x22] = 0x50;
  local_5c[0x23] = 0x51;
  local_5c[0x24] = 0x52;
  local_5c[0x25] = 0x53;
  local_5c[0x26] = 0x54;
  local_5c[0x27] = 0x55;
  local_5c[0x28] = 0x56;
  local_5c[0x29] = 0x57;
  local_5c[0x2a] = 0x58;
  local_5c[0x2b] = 0x59;
  local_5c[0x2c] = 0x5a;
  local_5c[0x2d] = 0x61;
  local_5c[0x2e] = 0x62;
  local_5c[0x2f] = 99;
  local_5c[0x30] = 100;
  local_5c[0x31] = 0x65;
  local_5c[0x32] = 0x66;
  local_5c[0x33] = 0x67;
  local_5c[0x34] = 0x68;
  local_5c[0x35] = 0x69;
  local_5c[0x36] = 0x6a;
  local_5c[0x37] = 0x6b;
  local_5c[0x38] = 0x6c;
  local_5c[0x39] = 0x6d;
  local_5c[0x3a] = 0x6e;
  local_5c[0x3b] = 0x6f;
  local_5c[0x3c] = 0x70;
  local_5c[0x3d] = 0x71;
  local_5c[0x3e] = 0x72;
  local_5c[0x3f] = 0x73;
  local_5c[0x40] = 0x74;
  local_5c[0x41] = 0x75;
  local_5c[0x44] = 0x76;
  local_5c[0x45] = 0x77;
  local_5c[0x46] = 0x78;
  local_5c[0x47] = 0x79;
  local_5c[0x48] = 0x7a;
  /* ST_CALLSITE[005DF1E3]: CALL 0x0070d1f0; direct=0070D1F0 ccFntTy::operator_new */
  pHVar2 = st::fn_0070D1F0
                     (0x19d,&local_98,nullptr,local_5c,param_1,local_10,5,2,1,1,0x40011c,param_2
                     );
  return pHVar2;
}

// 005DF290 FUN_005df290
#line 4 "decomp/ST.exe/functions/005DF290/decomp.c"
/* [STReturnSemanticsApplier] forwarded_call_return.
   Evidence: every reachable RET receives full EAX from a trusted concrete callee with return type
   /WinDef.h/HDC; no intervening CALL or EAX/AX/AL/AH definition exists; machine CFG audit: used=4,
   ignored=0, unknown=0 */

HDC __cdecl st::fn_005DF290(int param_1,undefined *param_2,BYTE param_3)

{
  char cVar1;
  HDC pHVar2;
  int iVar3;
  uint uVar4;
  uint uVar5;
  char *pcVar6;
  LOGFONTA *pLVar7;
  char *pcVar8;
  CHAR *pCVar9;
  LOGFONTA local_98;
  byte local_5c [76];
  byte local_10 [12];

  pLVar7 = &local_98;
  for (iVar3 = 0xf; iVar3 != 0; iVar3 = iVar3 + -1) {
    pLVar7->lfHeight = 0;
    pLVar7 = reinterpret_cast<LOGFONTA *>(&pLVar7->lfWidth);
  }
  local_98.lfCharSet = param_3;
  uVar4 = 0xffffffff;
  pcVar6 = st::mutable_c_string("Verdana");
  do {
    pcVar8 = pcVar6;
    if (uVar4 == 0) break;
    uVar4 = uVar4 - 1;
    pcVar8 = pcVar6 + 1;
    cVar1 = *pcVar6;
    pcVar6 = pcVar8;
  } while (cVar1 != '\0');
  uVar4 = ~uVar4;
  local_98.lfHeight = -0xc;
  local_98.lfWidth = 0;
  local_98.lfEscapement = 0;
  local_98.lfOrientation = 0;
  local_98.lfWeight = 400;
  local_98.lfItalic = '\0';
  local_98.lfUnderline = '\0';
  local_98.lfStrikeOut = '\0';
  local_98.lfOutPrecision = '\x03';
  local_98.lfClipPrecision = '\x02';
  local_98.lfQuality = '\x01';
  local_98.lfPitchAndFamily = '\"';
  local_10[0] = 0;
  pcVar6 = pcVar8 + -uVar4;
  pCVar9 = local_98.lfFaceName;
  for (uVar5 = uVar4 >> 2; uVar5 != 0; uVar5 = uVar5 - 1) {
    *(undefined4 *)pCVar9 = *(undefined4 *)pcVar6;
    pcVar6 = pcVar6 + 4;
    pCVar9 = pCVar9 + 4;
  }
  local_10[1] = 0x1b;
  for (uVar4 = uVar4 & 3; uVar4 != 0; uVar4 = uVar4 - 1) {
    *pCVar9 = *pcVar6;
    pcVar6 = pcVar6 + 1;
    pCVar9 = pCVar9 + 1;
  }
  local_10[2] = 0x17;
  local_10[3] = 0x18;
  local_10[4] = 0x16;
  local_10[5] = 0x2f;
  local_10[6] = 0x2b;
  local_10[7] = 0x2c;
  local_10[8] = 0x2a;
  local_10[9] = 0xb;
  local_10[10] = 0xc;
  local_5c[0] = 0x22;
  local_5c[1] = 0x27;
  local_5c[2] = 0x28;
  local_5c[3] = 0x29;
  local_5c[4] = 0x2c;
  local_5c[5] = 0x2d;
  local_5c[6] = 0x2e;
  local_5c[7] = 0x30;
  local_5c[8] = 0x31;
  local_5c[9] = 0x32;
  local_5c[10] = 0x33;
  local_5c[0xb] = 0x34;
  local_5c[0xc] = 0x35;
  local_5c[0xd] = 0x36;
  local_5c[0xe] = 0x37;
  local_5c[0xf] = 0x38;
  local_5c[0x10] = 0x39;
  local_5c[0x11] = 0x41;
  local_5c[0x12] = 0x42;
  local_5c[0x13] = 0x43;
  local_5c[0x14] = 0x44;
  local_5c[0x15] = 0x45;
  local_5c[0x16] = 0x46;
  local_5c[0x17] = 0x47;
  local_5c[0x18] = 0x48;
  local_5c[0x19] = 0x49;
  local_5c[0x1a] = 0x4a;
  local_5c[0x1b] = 0x4b;
  local_5c[0x1c] = 0x4c;
  local_5c[0x1d] = 0x4d;
  local_5c[0x1e] = 0x4e;
  local_5c[0x1f] = 0x4f;
  local_5c[0x20] = 0xd;
  local_5c[0x42] = 0xd;
  local_5c[0x21] = 10;
  local_5c[0x43] = 10;
  local_5c[0x22] = 0x50;
  local_5c[0x23] = 0x51;
  local_5c[0x24] = 0x52;
  local_5c[0x25] = 0x53;
  local_5c[0x26] = 0x54;
  local_5c[0x27] = 0x55;
  local_5c[0x28] = 0x56;
  local_5c[0x29] = 0x57;
  local_5c[0x2a] = 0x58;
  local_5c[0x2b] = 0x59;
  local_5c[0x2c] = 0x5a;
  local_5c[0x2d] = 0x61;
  local_5c[0x2e] = 0x62;
  local_5c[0x2f] = 99;
  local_5c[0x30] = 100;
  local_5c[0x31] = 0x65;
  local_5c[0x32] = 0x66;
  local_5c[0x33] = 0x67;
  local_5c[0x34] = 0x68;
  local_5c[0x35] = 0x69;
  local_5c[0x36] = 0x6a;
  local_5c[0x37] = 0x6b;
  local_5c[0x38] = 0x6c;
  local_5c[0x39] = 0x6d;
  local_5c[0x3a] = 0x6e;
  local_5c[0x3b] = 0x6f;
  local_5c[0x3c] = 0x70;
  local_5c[0x3d] = 0x71;
  local_5c[0x3e] = 0x72;
  local_5c[0x3f] = 0x73;
  local_5c[0x40] = 0x74;
  local_5c[0x41] = 0x75;
  local_5c[0x44] = 0x76;
  local_5c[0x45] = 0x77;
  local_5c[0x46] = 0x78;
  local_5c[0x47] = 0x79;
  local_5c[0x48] = 0x7a;
  /* ST_CALLSITE[005DF492]: CALL 0x0070d1f0; direct=0070D1F0 ccFntTy::operator_new */
  pHVar2 = st::fn_0070D1F0
                     (0x19d,&local_98,nullptr,local_5c,param_1,local_10,5,2,1,0,0x40011c,param_2
                     );
  return pHVar2;
}

// 005DF930 FUN_005df930
#line 4 "decomp/ST.exe/functions/005DF930/decomp.c"
void __stdcall st::fn_005DF930(int param_1,uint param_2,int param_3)

{
  int iVar1;
  uint uVar2;
  uint *puVar3;
  uint *puVar4;
  puVar3 = (undefined4 *)(param_1 + param_2 * 0x9e);
  puVar4 = puVar3;
  for (uVar2 = (param_3 * 0x4f & 0x7fffffffU) >> 1; uVar2 != 0; uVar2 = uVar2 - 1) {
    *puVar4 = 0;
    puVar4 = puVar4 + 1;
  }
  for (uVar2 = param_3 * 0x9e & 3; uVar2 != 0; uVar2 = uVar2 - 1) {
    *(undefined1 *)puVar4 = 0;
    puVar4 = (undefined4 *)((int)puVar4 + 1);
  }
  if (param_2 < param_2 + param_3) {
    puVar3 = puVar3 + 1;
    iVar1 = (param_2 + param_3) - param_2;
    do {
      *puVar3 = 0xffffffff;
      puVar3 = (undefined4 *)((int)puVar3 + 0x9e);
      iVar1 = iVar1 + -1;
    } while (iVar1 != 0);
  }
  return;
}

// 005DF9B0 FUN_005df9b0
#line 4 "decomp/ST.exe/functions/005DF9B0/decomp.c"
void __stdcall st::fn_005DF9B0(int param_1,uint param_2,int param_3)

{
  int iVar1;
  uint uVar2;
  uint *puVar3;
  uint *puVar4;
  puVar3 = (undefined4 *)(param_1 + param_2 * 0x3e);
  puVar4 = puVar3;
  for (uVar2 = (param_3 * 0x1f & 0x7fffffffU) >> 1; uVar2 != 0; uVar2 = uVar2 - 1) {
    *puVar4 = 0;
    puVar4 = puVar4 + 1;
  }
  for (uVar2 = param_3 * 0x3e & 3; uVar2 != 0; uVar2 = uVar2 - 1) {
    *(undefined1 *)puVar4 = 0;
    puVar4 = (undefined4 *)((int)puVar4 + 1);
  }
  if (param_2 < param_3 + param_2) {
    iVar1 = (param_3 + param_2) - param_2;
    do {
      *puVar3 = 0xffffffff;
      puVar3 = (undefined4 *)((int)puVar3 + 0x3e);
      iVar1 = iVar1 + -1;
    } while (iVar1 != 0);
  }
  return;
}
