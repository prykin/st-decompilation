#include "st/generated.hpp"
// Generated translation unit: source/recovered/by_address/004B.cpp

// 004B0250 FUN_004b0250
#line 4 "decomp/ST.exe/functions/004B0250/decomp.c"
undefined4 __cdecl
st::fn_004B0250(uint param_1,int param_2,int *param_3,int *param_4,int *param_5,int param_6,int param_7
            )

{
  int scalar_local_34;
  int scalar_local_1c;
  int param_1_after_write;

  byte bVar1;
  char cVar2;
  uint uVar3;
  short sVar4;
  dword dVar5;
  int iVar6;
  int iVar12;
  int iVar7;
  int local_EAX_1940;
  short sVar8;
  int iVar9;
  uint uVar10;
  short *psVar11;
  int iVar13;
  uint uVar14;
  short sVar15;
  int iVar16;
  bool bVar18;
  int local_88 [10];
  int local_60;
  int local_5c;
  int local_58;
  int local_54;
  int local_50;
  int local_4c;
  uint local_48;
  int local_44;
  int local_40;
  int local_3c;
  short *local_38;
  short *local_34;
  short local_2e;
  DArrayTy *local_2c;
  char *local_28;
  short local_22;
  int local_20;
  short *local_1c;
  int local_18;
  int local_14;
  short *local_10;
  STFishC *local_c;
  short *local_8;

  local_3c = -1;
  local_54 = -1;
  local_50 = -1;
  local_88[8] = 0;
  local_48 = 0;
  sVar15 = g_worldGrid.sizeY;
  if (g_worldGrid.sizeY <= g_worldGrid.sizeX) {
    sVar15 = g_worldGrid.sizeX;
  }
  local_88[9] = (int)sVar15 / (int)(uint)DAT_008087c6;

  local_40 = st::fn_00405C45(param_1,param_2 + -0x32,0);

  local_10 = static_cast<short *>(st::fn_006AAC70(g_worldGrid.planeStride * 5));
  local_2c = st::fn_006AE290(nullptr,10,4,10);
  local_18 = 0;
  do {
    scalar_local_34 = g_worldGrid.planeStride * local_18; /* split integer lifetime from pointer-typed SSA storage */
    local_14 = 0;
    uVar10 = STPiece<0,4>(g_worldGrid);
    if (0 < g_worldGrid.sizeY) {
      do {
        iVar16 = 0;
        if (0 < (short)uVar10) {
          psVar11 = (short *)((short)uVar10 * local_14 + scalar_local_34);
          scalar_local_1c = (int)psVar11 * 8; /* split integer lifetime from pointer-typed SSA storage */
          local_8 = psVar11;
          do {
            local_c = *(STFishC **)(scalar_local_1c + (int)g_worldGrid.cells);
            if (local_c == nullptr) {
              sVar15 = (short)iVar16;
              if (((((sVar15 < 0) || ((short)uVar10 <= sVar15)) ||
                   (sVar8 = (short)local_14, sVar8 < 0)) ||
                  ((g_worldGrid.sizeY <= sVar8 || (sVar4 = (short)local_18, sVar4 < 0)))) ||
                 (g_worldGrid.sizeZ <= sVar4)) {
LAB_004b03a2:
                *(undefined1 *)((int)psVar11 + iVar16 + (int)local_10) = 3;
              }
              else if (STGridAt3D(g_pathingGrid, sVar15, sVar8, sVar4) == 0) {
                *(undefined1 *)((int)psVar11 + iVar16 + (int)local_10) = 0;
              }
              else {
                if (STGridAt3D(g_pathingGrid, sVar15, sVar8, sVar4) == -1) goto LAB_004b03a2;
                *(undefined1 *)((int)psVar11 + iVar16 + (int)local_10) = 1;
              }
            }
            else {
              if (((uint)local_c->field_0024 < 8) &&
                 ((g_playSystem_00802A38 == nullptr ||
                  (g_bulkInitializedRecords_008087C7[local_c->field_0024].field_0022 < 8)))) {
                bVar1 = (byte)local_c->field_0024;
                local_28 = (char *)STReplaceLowByte((uint32_t)(local_28), (uint8_t)(bVar1));
                if (g_app_00806728->field_146F == '\0') {
                  if (bVar1 == (byte)param_1) {
LAB_004b04c9:
                    iVar9 = 0;
                  }
                  else {
                    uVar3 = (uint)bVar1;
                    uVar14 = param_1 & 0xff;
                    cVar2 = (&g_app_00806728->field_0x142f)[uVar14 + uVar3 * 8];
                    if ((cVar2 == '\0') &&
                       (psVar11 = local_8,
                       (&g_app_00806728->field_0x142f)[uVar3 + uVar14 * 8] == '\0')) {
                      iVar9 = -2;
                    }
                    else if ((cVar2 == '\x01') &&
                            (psVar11 = local_8,
                            (&g_app_00806728->field_0x142f)[uVar3 + uVar14 * 8] == '\0')) {
                      iVar9 = -1;
                    }
                    else if ((cVar2 == '\0') &&
                            (psVar11 = local_8,
                            (&g_app_00806728->field_0x142f)[uVar3 + uVar14 * 8] == '\x01')) {
                      iVar9 = 1;
                    }
                    else {
                      if ((cVar2 != '\x01') ||
                         ((&g_app_00806728->field_0x142f)[uVar3 + uVar14 * 8] != '\x01'))
                      goto LAB_004b04c9;
                      iVar9 = 2;
                    }
                  }
                  bVar18 = iVar9 < 0;
                }
                else {
                  bVar18 = (&g_app_00806728->field_0x11ca)[(param_1 & 0xff) * 0x51] !=
                           (&g_app_00806728->field_0x11ca)[(uint)bVar1 * 0x51];
                }
                if (bVar18) {
                  *(undefined1 *)((int)psVar11 + iVar16 + (int)local_10) = 4;
                  /* ST_CALLSITE[004B04E7]: CALL dword ptr [EDX + 0x2c] */
                  dVar5 = local_c->vfunc_2C();
                  if (((&st_global_00790728.vfunc_4)[dVar5] ==
                       (icall_004A0EE0_STGroupBoatC__vfunc_4_for_STGroupBoatC *)0x2) ||
                     /* ST_CALLSITE[004B04F9]: CALL dword ptr [EAX + 0x2c] */
                     ((dVar5 = local_c->vfunc_2C(), dVar5 == 0x78 &&
                      ((&st_global_00790728.vfunc_4)[*(int *)&local_c->field_0x259] ==
                       (icall_004A0EE0_STGroupBoatC__vfunc_4_for_STGroupBoatC *)0x2)))) {

                    st::fn_006AE1C0(local_2c,&local_c);
                  }
                  goto LAB_004b057d;
                }
              }
              /* ST_CALLSITE[004B0528]: CALL dword ptr [EDX + 0x2c] */
              dVar5 = local_c->vfunc_2C();
              if (((&st_global_00790728.vfunc_4)[dVar5] ==
                   (icall_004A0EE0_STGroupBoatC__vfunc_4_for_STGroupBoatC *)0x2) ||
                 /* ST_CALLSITE[004B0540]: CALL dword ptr [EAX + 0x2c] */
                 ((dVar5 = local_c->vfunc_2C(), dVar5 == 0x78 &&
                  ((&st_global_00790728.vfunc_4)[*(int *)&local_c->field_0x259] ==
                   (icall_004A0EE0_STGroupBoatC__vfunc_4_for_STGroupBoatC *)0x2)))) {
                *(undefined1 *)((int)psVar11 + iVar16 + (int)local_10) = 6;

                st::fn_006AE1C0(local_2c,&local_c);
              }
              else {
                *(undefined1 *)((int)psVar11 + iVar16 + (int)local_10) = 5;
              }
            }
LAB_004b057d:
            iVar16 = iVar16 + 1;
            local_1c = local_1c + 4;
            uVar10 = STPiece<0,4>(g_worldGrid);
          } while (iVar16 < g_worldGrid.sizeX);
        }
        local_14 = local_14 + 1;
      } while (local_14 < g_worldGrid.sizeY);
    }
    local_18 = local_18 + 1;
  } while (local_18 < 4);
  if (g_array_007FA150 != nullptr) {
    g_array_007FA150->iteratorIndex = 0;

    iVar16 = st::fn_006B1190(g_array_007FA150,reinterpret_cast<byte *>(&local_c));
    while (-1 < iVar16) {
      if (local_c != nullptr) {
        /* ST_CALLSITE[004B05F1]: CALL 0x004018c5; direct=004018C5 STFishC::sub_004162B0 */
        st::fn_004018C5(local_c,&local_22,(short *)((int)&param_2 + 2),&local_2e);
        *(undefined1 *)
         ((int)local_10 +
         (int)local_22 +
         (int)local_2e * (int)g_worldGrid.planeStride + (int)STPiece<2,2>(param_2) * (int)g_worldGrid.sizeX)
             = 2;
      }

      iVar16 = st::fn_006B1190(g_array_007FA150,reinterpret_cast<byte *>(&local_c));
    }
  }
  local_18 = 0;
  uVar10 = STPiece<0,4>(g_worldGrid);
  sVar15 = g_worldGrid.sizeY;
  do {
    local_14 = 0;
    if (0 < sVar15) {
      do {
        local_8 = (short *)(short)uVar10;
        iVar16 = 0;
        if (0 < (int)local_8) {
          do {
            iVar9 = (int)g_worldGrid.planeStride;
            iVar13 = (int)local_8 * local_14;
            if (((*(char *)(iVar13 + iVar9 * local_18 + iVar16 + (int)local_10) == '\0') &&
                ((local_18 < 1 ||
                 (*(char *)((local_18 + -1) * iVar9 + iVar13 + iVar16 + (int)local_10) == '\x03'))))
               && ((3 < local_18 ||
                   (((cVar2 = *(char *)((local_18 + 1) * iVar9 + iVar13 + iVar16 + (int)local_10),
                     cVar2 != '\x01' && (cVar2 != '\x03')) && (cVar2 != '\x02')))))) {
              local_34 = (short *)(iVar9 * local_18 + (int)local_10);
              memset(local_88, 0, 0x20); /* compiler bulk-zero initialization */
              param_1_after_write = 0; /* compiler stack-slot lifetime split */
              if (0 < local_40) {
                local_20 = local_14 + -1;
                local_58 = (local_14 + 1) * (int)local_8;
                local_60 = (int)local_8 * local_20;
                local_4c = -(int)local_8;
                local_38 = (short *)(local_58 + (int)local_34);
                local_1c = (short *)(local_60 + (int)local_34);
                iVar9 = 1;
                local_28 = (char *)((int)local_34 + iVar16 + iVar13 + -1);
                local_44 = iVar16 - local_14;
                local_5c = local_14 - iVar16;
                do {
                  if ((local_88[0] == 0) && (iVar9 + iVar16 < (int)local_8)) {
                    cVar2 = *(char *)((int)local_34 + iVar9 + iVar16 + iVar13);
                    if ((cVar2 == '\x01') || (cVar2 == '\x03')) {
                      local_88[0] = 1;
                    }
                    else {
                      param_1_after_write = param_1_after_write + 1;
                    }
                  }
                  if ((local_88[1] == 0) && (-1 < local_44 + local_20)) {
                    if ((*local_28 == '\x01') || (*local_28 == '\x03')) {
                      local_88[1] = 1;
                    }
                    else {
                      param_1_after_write = param_1_after_write + 1;
                    }
                  }
                  if ((local_88[2] == 0) && (local_5c + iVar9 + iVar16 < (int)g_worldGrid.sizeY)) {
                    if ((*(char *)((int)local_38 + iVar16) == '\x01') ||
                       (*(char *)((int)local_38 + iVar16) == '\x03')) {
                      local_88[2] = 1;
                    }
                    else {
                      param_1_after_write = param_1_after_write + 1;
                    }
                  }
                  if ((local_88[3] == 0) && (-1 < local_20)) {
                    if ((*(char *)((int)local_1c + iVar16) == '\x01') ||
                       (*(char *)((int)local_1c + iVar16) == '\x03')) {
                      local_88[3] = 1;
                    }
                    else {
                      param_1_after_write = param_1_after_write + 1;
                    }
                  }
                  if (iVar9 * iVar9 < (local_40 * local_40) / 2) {
                    if (((local_88[4] == 0) && (iVar9 + iVar16 + local_5c < (int)g_worldGrid.sizeY))
                       && (iVar9 + iVar16 < (int)local_8)) {
                      cVar2 = *(char *)((int)local_38 + iVar16 + iVar9);
                      if ((cVar2 == '\x01') || (cVar2 == '\x03')) {
                        local_88[4] = 1;
                      }
                      else {
                        param_1_after_write = param_1_after_write + 1;
                      }
                    }
                    if (((local_88[5] == 0) && (-1 < local_20)) && (-1 < local_44 + local_20)) {
                      cVar2 = *(char *)((int)local_34 + iVar16 + (local_60 - iVar9));
                      if ((cVar2 == '\x01') || (cVar2 == '\x03')) {
                        local_88[5] = 1;
                      }
                      else {
                        param_1_after_write = param_1_after_write + 1;
                      }
                    }
                    if (((local_88[6] == 0) && (local_5c + iVar9 + iVar16 < (int)g_worldGrid.sizeY))
                       && (-1 < local_44 + local_20)) {
                      cVar2 = *(char *)((int)local_34 + iVar16 + (local_58 - iVar9));
                      if ((cVar2 == '\x01') || (cVar2 == '\x03')) {
                        local_88[6] = 1;
                      }
                      else {
                        param_1_after_write = param_1_after_write + 1;
                      }
                    }
                    if (((local_88[7] == 0) && (-1 < local_20)) && (iVar9 + iVar16 < (int)local_8))
                    {
                      cVar2 = *(char *)((int)local_1c + iVar16 + iVar9);
                      if ((cVar2 == '\x01') || (cVar2 == '\x03')) {
                        local_88[7] = 1;
                      }
                      else {
                        param_1_after_write = param_1_after_write + 1;
                      }
                    }
                  }
                  local_58 = local_58 + (int)local_8;
                  local_38 = (short *)((int)local_38 + (int)local_8);
                  local_60 = local_60 + local_4c;
                  iVar9 = iVar9 + 1;
                  local_1c = (short *)((int)local_1c + local_4c);
                  local_28 = local_28 + -1;
                  local_20 = local_20 + -1;
                } while (iVar9 <= local_40);
              }
              iVar9 = local_54;
              iVar13 = local_54;
              if (local_2c->count != 0) {
                iVar9 = -1;
                local_54 = -1;
                local_2c->iteratorIndex = 0;

                iVar6 = st::fn_006B1190(local_2c,reinterpret_cast<byte *>(&local_c));
                iVar13 = local_54;
                if (-1 < iVar6) {
                  iVar6 = local_40 / 2;
                  do {
                    /* ST_CALLSITE[004B099B]: CALL 0x004018c5; direct=004018C5 STFishC::sub_004162B0 */
                    st::fn_004018C5(local_c,&local_22,(short *)((int)&param_2 + 2),&local_2e);

                    iVar12 = st::fn_006ACED8((int)local_22,(int)STPiece<2,2>(param_2),iVar16,local_14);
                    if ((iVar12 <= iVar6) && ((iVar9 < 0 || (iVar12 < iVar9)))) {
                      iVar9 = iVar12;
                    }

                    iVar7 = st::fn_006B1190(local_2c,reinterpret_cast<byte *>(&local_c));
                    iVar13 = iVar9;
                  } while (-1 < iVar7);
                }
              }
              local_54 = iVar13;

              local_EAX_1940 = st::fn_006ACED8(iVar16,local_14,param_6,param_7);
              if (local_3c < 0) goto LAB_004b0a54;
              local_4c = local_EAX_1940 / local_88[9];
              if (local_4c <= local_3c / local_88[9]) {
                if (iVar9 < 0) {
                  if (local_50 < 0) {
LAB_004b0a3e:
                    if (((int)param_1_after_write <= (int)local_48) &&
                       ((param_1_after_write != local_48 || (local_3c < local_EAX_1940)))) goto LAB_004b0a79;
                  }
LAB_004b0a54:
                  local_48 = param_1_after_write;
                  *param_3 = iVar16;
                  *param_4 = local_14;
                  local_88[8] = 1;
                  *param_5 = local_18;
                  local_50 = iVar9;
                  local_3c = local_EAX_1940;
                }
                else if (-1 < local_50) {
                  if (iVar9 < 0) goto LAB_004b0a3e;
                  if ((local_50 < iVar9) ||
                     ((iVar9 == local_50 &&
                      (((int)local_48 < (int)param_1_after_write ||
                       ((param_1_after_write == local_48 && (local_EAX_1940 <= local_3c))))))))
                  goto LAB_004b0a54;
                }
              }
            }
LAB_004b0a79:
            iVar16 = iVar16 + 1;
            local_8 = (short *)(int)g_worldGrid.sizeX;
            uVar10 = STPiece<0,4>(g_worldGrid);
          } while (iVar16 < (int)local_8);
        }
        local_14 = local_14 + 1;
        sVar15 = g_worldGrid.sizeY;
      } while (local_14 < g_worldGrid.sizeY);
    }
    local_18 = local_18 + 1;
    if (3 < local_18) {
      st::fn_006AE110(local_2c);
      st::fn_006A5E90(local_10);
      return local_88[8];
    }
  } while( true );
}

// 004B0F20 FUN_004b0f20
#line 4 "decomp/ST.exe/functions/004B0F20/decomp.c"
/* [STPrototypeApplier] Propagated parameter 2.
   Evidence: 004CDFD0 -> 004B0F20 @ 004CE028; FUN_004cdfd0 parameter param_2 | 0064D270 -> 004B0F20
   @ 0064D6D4; AiEventClassTy::__CreateObjPl parameter param_3; MOVSX at 0064D5DF establishes signed
   source width 2

   [STPrototypeApplier] Propagated parameter 3.
   Evidence: 004CDFD0 -> 004B0F20 @ 004CE028; FUN_004cdfd0 parameter param_3 | 0064D270 -> 004B0F20
   @ 0064D6D4; AiEventClassTy::__CreateObjPl parameter param_4; MOVSX at 0064D5E3 establishes signed
   source width 2

   [STPrototypeApplier] Propagated parameter 4.
   Evidence: 0064D270 -> 004B0F20 @ 0064D6D4; AiEventClassTy::__CreateObjPl parameter param_5; MOVSX
   at 0064D5E7 establishes signed source width 2

   [STPrototypeApplier] Propagated parameter 5.
   Evidence: 004CDFD0 -> 004B0F20 @ 004CE028; zero-filled partial register load at 004CE011 |
   0064D270 -> 004B0F20 @ 0064D6D4; AiEventClassTy::__CreateObjPl parameter param_6

   [STReturnSemanticsApplier] forwarded_call_return.
   Evidence: every reachable RET receives full EAX from a trusted concrete callee with return type
   /int; every later accumulator definition is an exact full-width integer transform of that value;
   at least two resolved callers confirm that the entry is an externally observed ABI boundary;
   machine CFG audit: used=1, ignored=1, unknown=0 */

int __cdecl
st::fn_004B0F20(int param_1,int param_2,int param_3,int param_4,int param_5,uint param_6,int param_7,
            char *param_8,undefined4 param_9,undefined4 param_10)

{
  int iVar1_mg1;
  uint *puVar2;
  uint local_74;
  int local_70;
  uint local_6c;
  uint local_68;
  uint local_64;
  uint local_60;
  int local_5c;
  uint local_58;
  uint local_54;
  uint local_50;
  int local_4c;
  int local_48;
  int local_44;
  int local_40;
  uint local_3c;
  int local_38;
  char local_34 [15];
  uint local_25;
  uint local_21;
  uint local_1d;
  uint local_9;
  puVar2 = &local_74;
  memset(puVar2, 0, 0x6f); /* compiler bulk-zero initialization */
  puVar2 = reinterpret_cast<uint *>(((byte *)puVar2 + 0x6c));
  local_64 = *(undefined4 *)(&DAT_00791d68 + param_2 * 4);
  local_4c = param_2;
  local_48 = param_3;
  local_40 = param_5;
  local_44 = param_4;
  local_68 = 1;
  local_6c = 1;
  local_70 = param_1;
  local_74 = 0x3e9;
  local_9 = 0;
  local_54 = 3;
  local_58 = 1;
  local_5c = param_1;
  local_60 = 1000;
  local_3c = param_6;
  local_38 = param_1;
  if (param_7 != 0xff) {
    local_38 = param_7;
  }
  local_50 = local_64;
  if (param_8 != nullptr) {
    st::fn_0072E340(local_34,param_8,0xe);
  }
  local_25 = param_9;
  local_21 = param_10;
  local_1d = 100;
  /* ST_CALLSITE[004B0FEA]: CALL 0x00401bc2; direct=00401BC2 STPlaySystemC::CreateGameObject */
  iVar1_mg1 = st::fn_00401BC2(g_playSystem_00802A38,0x3e9,0,0,st::machine_word_boundary_cast<undefined4>(&local_74),0);
  return iVar1_mg1;
}

// 004B1040 FUN_004b1040
#line 4 "decomp/ST.exe/functions/004B1040/decomp.c"
/* [STPrototypeApplier] Propagated parameter 2.
   Evidence: 0064D270 -> 004B1040 @ 0064D679; AiEventClassTy::__CreateObjPl parameter param_3; MOVSX
   at 0064D5DF establishes signed source width 2

   [STPrototypeApplier] Propagated parameter 3.
   Evidence: 0064D270 -> 004B1040 @ 0064D679; AiEventClassTy::__CreateObjPl parameter param_4; MOVSX
   at 0064D5E3 establishes signed source width 2

   [STPrototypeApplier] Propagated parameter 4.
   Evidence: 0064D270 -> 004B1040 @ 0064D679; AiEventClassTy::__CreateObjPl parameter param_5; MOVSX
   at 0064D5E7 establishes signed source width 2

   [STPrototypeApplier] Propagated parameter 5.
   Evidence: 0064D270 -> 004B1040 @ 0064D679; AiEventClassTy::__CreateObjPl parameter param_6 */

void __cdecl
st::fn_004B1040(int param_1,int param_2,int param_3,int param_4,int param_5,uint param_6,int param_7,
            char *param_8,undefined4 param_9,undefined4 param_10)

{
  uint *puVar2;
  uint local_5c;
  int local_58;
  uint local_54;
  uint local_50;
  uint local_4c;
  int local_48;
  int local_44;
  int local_40;
  int local_3c;
  uint local_38;
  int local_34;
  char local_30 [19];
  uint local_1d;
  uint local_15;
  puVar2 = &local_5c;
  memset(puVar2, 0, 0x57); /* compiler bulk-zero initialization */
  puVar2 = reinterpret_cast<uint *>(((byte *)puVar2 + 0x54));
  local_48 = param_2;
  local_50 = 3;
  local_4c = *(undefined4 *)(&DAT_00791d68 + param_2 * 4);
  local_44 = param_3;
  local_3c = param_5;
  local_40 = param_4;
  local_54 = 1;
  local_58 = param_1;
  local_5c = 1000;
  local_38 = param_6;
  local_34 = param_1;
  if (param_7 != 0xff) {
    local_34 = param_7;
  }
  if (param_8 != nullptr) {
    st::fn_0072E340(local_30,param_8,0xe);
  }
  local_1d = param_9;
  local_15 = param_10;
  /* ST_CALLSITE[004B10E1]: CALL 0x00401bc2; direct=00401BC2 STPlaySystemC::CreateGameObject */
  st::fn_00401BC2(g_playSystem_00802A38,1000,0,0,st::machine_word_boundary_cast<undefined4>(&local_5c),0);
  return;
}

// 004B1120 FUN_004b1120
#line 4 "decomp/ST.exe/functions/004B1120/decomp.c"
/* [STSwitchEnumApplier] Switch target param_2 uses
   /SubmarineTitans/Recovered/Enums/Global_sub_004B1120_param_2Enum. Cases:
   CASE_38=56;CASE_39=57;CASE_4F=79;CASE_5E=94;CASE_61=97 */

int __cdecl
st::fn_004B1120(int param_1,Global_sub_004B1120_param_2Enum param_2,int *param_3,int *param_4,
            int *param_5,int param_6,int param_7)

{
  short sVar1;
  int local_EAX_136;
  dword dVar2;
  int iVar2;
  int local_EAX_414;
  int iVar3;
  int *piVar4;
  int iVar5;
  int iVar6;
  int iVar7;
  int iVar8;
  STFishC *local_18;
  int local_14;
  int local_10;
  short local_a;
  short local_8;
  short local_6;

  local_14 = -1;
  /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
  if (param_6 == 0) {
    piVar4 = nullptr;
  }
  else {
    /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
    piVar4 = *(int **)(param_6 + 0x18);
  }

  local_10 = st::fn_00402829((short)*param_3,*param_4,*param_5,param_2,param_1,nullptr,
                                nullptr,nullptr,0,piVar4);
  if (local_10 == 0) {
    if ((&st_global_00790728.vfunc_4)[param_2] ==
        (icall_004A0EE0_STGroupBoatC__vfunc_4_for_STGroupBoatC *)0x1) {
      param_7 = 0;
      /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
      param_1 = 0;
      param_6 = 0;
      if (g_array_007FA150 != nullptr) {
        g_array_007FA150->iteratorIndex = 0;

        local_EAX_136 = st::fn_006B1190(g_array_007FA150,reinterpret_cast<byte *>(&local_18));
        if (-1 < local_EAX_136) {
          do {
            if (local_18 != nullptr) {
              switch(param_2) {
              case CASE_38:
                /* ST_CALLSITE[004B11E2]: CALL dword ptr [EAX + 0x2c] */
                dVar2 = local_18->vfunc_2C();
                if (dVar2 == 0xdc) {
LAB_004b1226:
                  /* ST_CALLSITE[004B1235]: CALL 0x004018c5; direct=004018C5 STFishC::sub_004162B0 */
                  st::fn_004018C5(local_18,&local_6,&local_8,&local_a);
                  if (((STGridAt3D(g_worldGrid, local_6, local_8, local_a).objects[0] ==
                        nullptr) && (local_a < 4)) &&

                     ((iVar2 = st::fn_006ACED8((int)local_6,(int)local_8,*param_3,*param_4),
                      local_14 < 0 || (iVar2 < local_14)))) {
                    param_1 = (int)local_8;
                    param_7 = (int)local_a;
                    param_6 = (int)local_6;
                    local_10 = 1;
                    local_14 = iVar2;
                  }
                }
                break;
              case CASE_39:
              case CASE_5E:
                /* ST_CALLSITE[004B11F4]: CALL dword ptr [EDX + 0x2c] */
                dVar2 = local_18->vfunc_2C();
                if (dVar2 == 0xdd) goto LAB_004b1226;
                break;
              case CASE_4F:
                /* ST_CALLSITE[004B1206]: CALL dword ptr [EAX + 0x2c] */
                dVar2 = local_18->vfunc_2C();
                if (dVar2 == 0xde) goto LAB_004b1226;
                break;
              case CASE_61:
                /* ST_CALLSITE[004B1218]: CALL dword ptr [EDX + 0x2c] */
                dVar2 = local_18->vfunc_2C();
                if (dVar2 == 0xe0) goto LAB_004b1226;
              }
            }

            local_EAX_414 = st::fn_006B1190(g_array_007FA150,reinterpret_cast<byte *>(&local_18));
          } while (-1 < local_EAX_414);
          if (local_10 != 0) {
            *param_3 = param_6;
            *param_4 = param_1;
            *param_5 = param_7;
            return local_10;
          }
        }
      }
    }
    else {
      sVar1 = g_worldGrid.sizeX;
      if (g_worldGrid.sizeX <= g_worldGrid.sizeY) {
        sVar1 = g_worldGrid.sizeY;
      }
      local_14 = 1;
      iVar5 = 0;
      if (1 < sVar1) {
        do {
          local_10 = iVar5;
          iVar6 = 0;
          iVar5 = local_14;
          if ((param_7 < local_14) && (g_worldGrid.sizeZ != 1 && -1 < g_worldGrid.sizeZ + -1)) {
            do {
              iVar7 = *param_3 - iVar5;
              if (iVar7 <= *param_3 + iVar5) {
                do {
                  if ((-1 < iVar7) && (iVar7 < g_worldGrid.sizeX)) {
                    iVar8 = *param_4 - iVar5;
                    if ((-1 < iVar8) && (iVar8 < g_worldGrid.sizeY)) {
                      if (param_6 == 0) {
                        piVar4 = nullptr;
                      }
                      else {
                        /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
                        piVar4 = *(int **)(param_6 + 0x18);
                      }

                      iVar3 = st::fn_00402829((short)iVar7,iVar8,iVar6,param_2,param_1,
                                                 nullptr,nullptr,nullptr,0,piVar4);
                      iVar5 = local_14;
                      if (iVar3 == 0) goto LAB_004b13a9;
LAB_004b14f8:
                      *param_3 = iVar7;
                      *param_4 = iVar8;
                      goto LAB_004b150e;
                    }
LAB_004b13a9:
                    iVar8 = *param_4 + iVar5;
                    if ((-1 < iVar8) && (iVar8 < g_worldGrid.sizeY)) {
                      if (param_6 == 0) {
                        piVar4 = nullptr;
                      }
                      else {
                        /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
                        piVar4 = *(int **)(param_6 + 0x18);
                      }

                      iVar3 = st::fn_00402829((short)iVar7,iVar8,iVar6,param_2,param_1,
                                                 nullptr,nullptr,nullptr,0,piVar4);
                      iVar5 = local_14;
                      if (iVar3 != 0) goto LAB_004b14f8;
                    }
                  }
                  iVar7 = iVar7 + 1;
                } while (iVar7 <= *param_3 + iVar5);
              }
              iVar7 = *param_4;
              iVar8 = (iVar7 - iVar5) + 1;
              if (iVar8 <= iVar7 + -1 + iVar5) {
                do {
                  if ((-1 < iVar8) && (iVar8 < g_worldGrid.sizeY)) {
                    iVar7 = iVar7 - iVar5;
                    if ((-1 < iVar7) && (iVar7 < g_worldGrid.sizeX)) {
                      if (param_6 == 0) {
                        piVar4 = nullptr;
                      }
                      else {
                        /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
                        piVar4 = *(int **)(param_6 + 0x18);
                      }

                      iVar3 = st::fn_00402829((short)iVar7,iVar8,iVar6,param_2,param_1,
                                                 nullptr,nullptr,nullptr,0,piVar4);
                      iVar5 = local_14;
                      if (iVar3 != 0) goto LAB_004b1504;
                    }
                    iVar7 = *param_3 + iVar5;
                    if ((-1 < iVar7) && (iVar7 < g_worldGrid.sizeX)) {
                      if (param_6 == 0) {
                        piVar4 = nullptr;
                      }
                      else {
                        /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
                        piVar4 = *(int **)(param_6 + 0x18);
                      }

                      iVar3 = st::fn_00402829((short)iVar7,iVar8,iVar6,param_2,param_1,
                                                 nullptr,nullptr,nullptr,0,piVar4);
                      iVar5 = local_14;
                      if (iVar3 != 0) {
LAB_004b1504:
                        *param_3 = iVar7;
                        *param_4 = iVar8;
LAB_004b150e:
                        *param_5 = iVar6;
                        return 1;
                      }
                    }
                  }
                  iVar8 = iVar8 + 1;
                  iVar7 = *param_4;
                } while (iVar8 <= iVar7 + -1 + iVar5);
              }
              iVar6 = iVar6 + 1;
            } while (iVar6 < g_worldGrid.sizeZ + -1);
          }
          local_14 = iVar5 + 1;
          iVar5 = local_10;
          if (sVar1 <= local_14) {
            return local_10;
          }
        } while( true );
      }
    }
  }
  return local_10;
}

// 004B1690 FUN_004b1690
#line 4 "decomp/ST.exe/functions/004B1690/decomp.c"
/* [STReturnSemanticsApplier] machine_word_predicate.
   Evidence: every reachable RET is immediately dominated by an exact full-EAX definition of 0 or 1,
   and at least two resolved callers consume the machine word; machine CFG audit: used=5, ignored=0,
   unknown=0 */

int __cdecl st::fn_004B1690(int param_1,int param_2,int param_3,int param_4,int param_5)

{
  bool bVar1;
  short sVar2;
  int iVar3;
  short sVar4;
  int iVar5;
  short sVar6;
  short sVar7;
  int iVar8;
  STFishC *local_10;
  int local_c;
  uint local_8;
  if ((((param_1 < 0) || ((int)g_worldGrid.sizeX < param_1 + 1)) || (param_2 < 0)) ||
     ((((int)g_worldGrid.sizeY < param_2 + 1 || (param_3 < 0)) ||
      ((int)g_worldGrid.sizeZ < param_3 + 1)))) {
cf_break_loop_004B1816:
    bVar1 = false;
  }
  else {
    bVar1 = true;
    local_10 = (STFishC *)0x1;
    iVar8 = param_1;
    if (param_1 < param_1 + 1) {
      do {
        iVar5 = param_2;
        if (param_2 < param_2 + 1) {
          do {
            iVar3 = param_3;
            if (param_3 < param_3 + 1) {
              do {
                sVar7 = (short)iVar8;
                if (sVar7 < 0) goto cf_break_loop_004B1816;
                sVar6 = (short)iVar5;
                sVar2 = (short)iVar3;
                if (((((sVar7 < g_worldGrid.sizeX) && (-1 < sVar6)) &&
                     ((sVar6 < g_worldGrid.sizeY &&
                      (((-1 < sVar2 && (sVar2 < g_worldGrid.sizeZ)) &&
                       (STGridAt3D(g_worldGrid, sVar7, sVar6, sVar2).objects[0] !=
                        nullptr)))))) || ((sVar7 < 0 || (g_worldGrid.sizeX <= sVar7))))
                   || ((sVar6 < 0 ||
                       (((g_worldGrid.sizeY <= sVar6 || (sVar2 < 0)) ||
                        ((g_worldGrid.sizeZ <= sVar2 ||
                         (STGridAt3D(g_pathingGrid, sVar7, sVar6, sVar2) != 0))))))))
                goto cf_break_loop_004B1816;
                iVar3 = iVar3 + 1;
              } while (iVar3 < param_3 + 1);
            }
            iVar5 = iVar5 + 1;
          } while (iVar5 < param_2 + 1);
        }
        bVar1 = true;
        iVar8 = iVar8 + 1;
      } while (iVar8 < param_1 + 1);
    }
  }
  local_8 = 0;
  /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
  if (param_4 == 0xdd) {
    local_8 = st::machine_word_boundary_cast<uint>(&DAT_007907ac);
  }
  else if (param_4 == 0xde) {
    local_8 = st::machine_word_boundary_cast<uint>(&DAT_007907d0);
  }
  if (bVar1) {
    local_c = 1;
    sVar7 = (short)param_3;
    if ((0 < param_3) && (iVar8 = param_1 + -1, iVar8 < param_1 + 2)) {
      do {
        iVar5 = param_2 + -1;
        if (iVar5 < param_2 + 2) {
          param_4 = iVar5 * 0xc;
          do {
            /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
            if (*(int *)(local_8 + param_4 + param_2 * -0xc + param_1 * -4 + iVar8 * 4 + 0x10) == 1)
            {
              sVar2 = sVar7 + -1;
              sVar6 = (short)iVar8;
              if ((-1 < sVar6) &&
                 ((((((sVar4 = (short)iVar5, sVar6 < g_worldGrid.sizeX && (-1 < sVar4)) &&
                     (sVar4 < g_worldGrid.sizeY)) && ((-1 < sVar2 && (sVar2 < g_worldGrid.sizeZ))))
                   && (STGridAt3D(g_worldGrid, sVar6, sVar4, sVar2).objects[0] !=
                       nullptr)) ||
                  ((((-1 < sVar6 && (sVar6 < g_worldGrid.sizeX)) &&
                    ((-1 < sVar4 &&
                     (((sVar4 < g_worldGrid.sizeY && (-1 < sVar2)) && (sVar2 < g_worldGrid.sizeZ))))
                    )) && (STGridAt3D(g_pathingGrid, sVar6, sVar4, sVar2) != -1)))))) {
                local_c = 0;
                goto LAB_004b199c;
              }
            }
            iVar5 = iVar5 + 1;
            param_4 = param_4 + 0xc;
          } while (iVar5 < param_2 + 2);
        }
        iVar8 = iVar8 + 1;
      } while (iVar8 < param_1 + 2);
    }
LAB_004b199c:
    sVar2 = g_worldGrid.sizeX;
    if (((param_5 == 0) && (local_c != 0)) &&
       ((local_c = 0, param_3 < 3 && (local_c = 1, iVar8 = param_1, param_1 < param_1 + 3)))) {
      do {
        if (param_2 < param_2 + 3) {
          iVar5 = param_2;
          do {
            iVar3 = st::fn_00404D3B((short)iVar8,(short)iVar5,sVar7 + 1);
            if ((iVar3 == 0) ||
               (iVar3 = st::fn_00404D3B((short)iVar8,(short)iVar5,sVar7 + 2), iVar3 == 0)) {
              local_c = 0;
              sVar2 = g_worldGrid.sizeX;
              goto LAB_004b1a39;
            }
            iVar5 = iVar5 + 1;
            sVar2 = g_worldGrid.sizeX;
          } while (iVar5 < param_2 + 3);
        }
        iVar8 = iVar8 + 1;
      } while (iVar8 < param_1 + 3);
    }
LAB_004b1a39:
    bVar1 = true;
    iVar8 = param_1;
    if (param_1 < param_1 + 3) {
      do {
        iVar5 = param_2;
        if (param_2 < param_2 + 3) {
          do {
            iVar3 = param_3;
            if (param_3 < param_3 + 1) {
              do {
                sVar7 = (short)iVar8;
                if ((((sVar7 < 0) || (sVar2 <= sVar7)) || (sVar6 = (short)iVar5, sVar6 < 0)) ||
                   (((g_worldGrid.sizeY <= sVar6 || (sVar4 = (short)iVar3, sVar4 < 0)) ||
                    (g_worldGrid.sizeZ <= sVar4)))) {
                  local_10 = nullptr;
                }
                else {
                  local_10 = reinterpret_cast<STFishC *>(g_worldGrid.cells
                             [(int)sVar6 * (int)sVar2 + (int)sVar4 * (int)g_worldGrid.planeStride +
                              (int)sVar7].objects[1]);
                  sVar2 = g_worldGrid.sizeX;
                }
                if ((local_10 != nullptr) && (*(int *)&local_10->field_0x20 != 0xbe)) {
                  bVar1 = false;
                  goto LAB_004b1b6e;
                }
                iVar3 = iVar3 + 1;
              } while (iVar3 < param_3 + 1);
            }
            iVar5 = iVar5 + 1;
          } while (iVar5 < param_2 + 3);
        }
        iVar8 = iVar8 + 1;
      } while (iVar8 < param_1 + 3);
    }
    if (g_array_007FA150 != nullptr) {
      g_array_007FA150->iteratorIndex = 0;
      iVar8 = st::fn_006B1190(g_array_007FA150,reinterpret_cast<byte *>(&local_10));
      while (-1 < iVar8) {
        if (local_10 != nullptr) {
          /* ST_CALLSITE[004B1B35]: CALL 0x004018c5; direct=004018C5 STFishC::sub_004162B0 */
          st::fn_004018C5
                    (local_10,(short *)((int)&param_4 + 2),(short *)((int)&param_5 + 2),
                     (short *)((int)&local_8 + 2));
          if (((STPiece<2,2>(param_4) == param_1) && (STPiece<2,2>(param_5) == param_2)) &&
             (STPiece<2,2>(local_8) == param_3)) {
            bVar1 = false;
          }
        }
        iVar8 = st::fn_006B1190(g_array_007FA150,reinterpret_cast<byte *>(&local_10));
      }
    }
LAB_004b1b6e:
    if ((local_c != 0) && (bVar1)) {
      return 1;
    }
  }
  return 0;
}

// 004B1CF0 FUN_004b1cf0
#line 4 "decomp/ST.exe/functions/004B1CF0/decomp.c"
int __cdecl st::fn_004B1CF0(int param_1,int *param_2,int *param_3,int *param_4)

{
  short sVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  int iVar5;
  int iVar6;
  int local_8;

  iVar2 = st::fn_00402A7C(*param_2,*param_3,*param_4,param_1,0);
  if (iVar2 == 0) {
    sVar1 = g_worldGrid.sizeX;
    if (g_worldGrid.sizeX <= g_worldGrid.sizeY) {
      sVar1 = g_worldGrid.sizeY;
    }
    iVar4 = 1;
    if (1 < sVar1) {
      do {
        local_8 = 0;
        if (g_worldGrid.sizeZ != 1 && -1 < g_worldGrid.sizeZ + -1) {
          do {
            iVar5 = *param_2 - iVar4;
            if (iVar5 <= *param_2 + iVar4) {
              do {
                if ((-1 < iVar5) && (iVar5 < g_worldGrid.sizeX)) {
                  iVar6 = *param_3 - iVar4;
                  if ((-1 < iVar6) &&
                     ((iVar6 < g_worldGrid.sizeY &&
                      (iVar3 = st::fn_00402A7C(iVar5,iVar6,local_8,param_1,0), iVar3 != 0)))) {
                    *param_2 = iVar5;
                    *param_3 = iVar6;
                    *param_4 = local_8;
                    return 1;
                  }
                  iVar6 = *param_3 + iVar4;
                  if (((-1 < iVar6) && (iVar6 < g_worldGrid.sizeY)) &&
                     (iVar3 = st::fn_00402A7C(iVar5,iVar6,local_8,param_1,0), iVar3 != 0)) {
                    *param_2 = iVar5;
                    *param_3 = iVar6;
                    *param_4 = local_8;
                    return 1;
                  }
                }
                iVar5 = iVar5 + 1;
              } while (iVar5 <= *param_2 + iVar4);
            }
            iVar5 = *param_3;
            iVar6 = (iVar5 - iVar4) + 1;
            if (iVar6 <= iVar5 + -1 + iVar4) {
              do {
                if ((-1 < iVar6) && (iVar6 < g_worldGrid.sizeY)) {
                  iVar5 = iVar5 - iVar4;
                  if ((-1 < iVar5) &&
                     ((iVar5 < g_worldGrid.sizeX &&
                      (iVar3 = st::fn_00402A7C(iVar5,iVar6,local_8,param_1,0), iVar3 != 0)))) {
                    *param_2 = iVar5;
                    *param_3 = iVar6;
                    *param_4 = local_8;
                    return 1;
                  }
                  iVar5 = *param_2 + iVar4;
                  if (((-1 < iVar5) && (iVar5 < g_worldGrid.sizeX)) &&
                     (iVar3 = st::fn_00402A7C(iVar5,iVar6,local_8,param_1,0), iVar3 != 0)) {
                    *param_2 = iVar5;
                    *param_3 = iVar6;
                    *param_4 = local_8;
                    return 1;
                  }
                }
                iVar6 = iVar6 + 1;
                iVar5 = *param_3;
              } while (iVar6 <= iVar5 + -1 + iVar4);
            }
            local_8 = local_8 + 1;
          } while (local_8 < g_worldGrid.sizeZ + -1);
        }
        iVar4 = iVar4 + 1;
      } while (iVar4 < sVar1);
    }
  }
  return iVar2;
}

// 004B1FB0 FUN_004b1fb0
#line 4 "decomp/ST.exe/functions/004B1FB0/decomp.c"
/* [STSwitchEnumApplier] Switch target param_1 uses
   /SubmarineTitans/Recovered/Enums/Global_sub_004B1FB0_param_1Enum. Cases:
   CASE_5E=94;CASE_61=97;CASE_DC=220;CASE_DD=221;CASE_DE=222
   [STAbiConsistencyApplier] full_eax_return target=return:-1: return=/int Evidence: all observed
   callers consume full EAX (2), none consume AL/AX, and every RET path defines full EAX; generic
   void/unsized transport requires at least two callers; sites=006777D0 @ 0067783D -> read as EAX on
   every CFG path | 006778C0 @ 00677922 -> read as EAX on every CFG path */

int __cdecl
st::fn_004B1FB0(Global_sub_004B1FB0_param_1Enum param_1,int *param_2,int *param_3,int param_4,
            int param_5,int param_6,int param_7)

{
  int iVar1;
  int iVar4;
  Global_sub_004B1FB0_param_1Enum GVar2;
  int iVar3;
  int iVar5;
  STWorldObject *this;
  int local_1c;
  STFishC *local_18;
  int local_14;
  int local_10;
  short local_a;
  short local_8;
  short local_6;

  local_1c = 0;
  local_14 = 0;
  local_10 = 0;
  if (param_2 != nullptr) {
    *param_2 = 0;
  }
  if (param_3 != nullptr) {
    *param_3 = 0;
  }
  if (param_1 == 0xe2) {
    if (param_2 != nullptr) {
      *param_2 = 1;
    }
    iVar1 = param_7 + param_5;
    iVar5 = 0;
    for (; param_5 < iVar1; param_5 = param_5 + 1) {
      if ((-1 < param_5) && (param_5 < g_worldGrid.sizeY)) {
        for (iVar3 = param_4; iVar3 < param_6 + param_4; iVar3 = iVar3 + 1) {
          if ((-1 < iVar3) && (iVar3 < g_worldGrid.sizeX)) {
            iVar5 = iVar5 + (uint)*(byte *)(g_worldGrid.sizeX * param_5 + DAT_007fa168 + iVar3);
          }
        }
      }
    }
    if (param_3 != nullptr) {
      *param_3 = iVar5;
      return 0;
    }
  }
  else if (g_array_007FA150 != nullptr) {
    g_array_007FA150->iteratorIndex = 0;

    iVar4 = st::fn_006B1190(g_array_007FA150,reinterpret_cast<byte *>(&local_18));
    while (-1 < iVar4) {
      if (((local_18 != nullptr) &&
          /* ST_CALLSITE[004B209D]: CALL dword ptr [EDX + 0x2c] */
          (GVar2 = local_18->vfunc_2C(), GVar2 == param_1)) &&
         /* ST_CALLSITE[004B20B8]: CALL 0x004018c5; direct=004018C5 STFishC::sub_004162B0 */
         (((st::fn_004018C5(local_18,&local_8,&local_6,&local_a), param_4 < 0 ||
           (((param_5 < 0 || (param_6 < 0)) || (param_7 < 0)))) ||
          ((((param_4 <= local_8 && ((int)local_8 < param_6 + param_4)) && (param_5 <= local_6)) &&
           ((int)local_6 < param_7 + param_5)))))) {
        local_1c = local_1c + 1;
        if (((local_8 < 0) || (g_worldGrid.sizeX <= local_8)) ||
           ((local_6 < 0 ||
            (((g_worldGrid.sizeY <= local_6 || (local_a < 0)) || (g_worldGrid.sizeZ <= local_a))))))
        {
          this = nullptr;
        }
        else {
          this = STGridAt3D(g_worldGrid, local_8, local_6, local_a).objects[0];
        }
        switch(param_1) {
        case CASE_5E:
        case CASE_DD:
          local_10 = 0x39;
          break;
        case CASE_61:
          local_10 = 0xe0;
          break;
        case CASE_DC:
          local_10 = 0x38;
          break;
        case CASE_DE:
          local_10 = 0x4f;
        }
        if (((this == nullptr) || (this->value_20 != 1000)) ||
           /* ST_CALLSITE[004B21BF]: CALL dword ptr [EDX + 0x2c] */
           (iVar5 = this->GetObjectTypeId(), iVar5 != local_10)) {
          local_14 = local_14 + *(int *)&local_18->field_0x259;
        }
        else {
          /* ST_CALLSITE[004B21CD]: CALL dword ptr [EAX + 0x88]; [STIndirectCallsiteApplier] exact slot 0x88; mode=machine-word; signature=__thiscall;/undefined4;pointer:/SubmarineTitans/Recovered/GlobalRecords/STWorldObject;/undefined4 */
          iVar5 = this->vfunc_88(0);
          local_14 = local_14 + iVar5;
        }
      }

      iVar4 = st::fn_006B1190(g_array_007FA150,reinterpret_cast<byte *>(&local_18));
    }
    if (param_2 != nullptr) {
      *param_2 = local_1c;
    }
    if (param_3 != nullptr) {
      *param_3 = local_14;
    }
  }
  return 0;
}

// 004B2390 FUN_004b2390
#line 4 "decomp/ST.exe/functions/004B2390/decomp.c"
/* [STPrototypeApplier] Propagated parameter 4.
   Evidence: 004B2520 -> 004B2390 @ 004B25DA | 004B2520 -> 004B2390 @ 004B2996 | 004B2520 ->
   004B2390 @ 004B29F2 | 004B2520 -> 004B2390 @ 004B2A8B | 004B2520 -> 004B2390 @ 004B2ADB

   [STPrototypeApplier] Propagated parameter 3.
   Evidence: 004B23F3 TEST SI,SI classifies dword parameter loaded at 004B23E1 | 004B23F8 CMP
   SI,word ptr [0x007fb244] classifies dword parameter loaded at 004B23E1 | 004B2520 -> 004B2390 @
   004B25DA; FUN_004b2520 parameter param_5
   [STAbiConsistencyApplier] full_eax_return target=return:-1: return=/int Evidence: all observed
   callers consume full EAX (5), none consume AL/AX, and every RET path defines full EAX; generic
   void/unsized transport requires at least two callers; sites=004B2520 @ 004B25DA -> read as EAX on
   every CFG path | 004B2520 @ 004B2996 -> read as EAX on every CFG path | 004B2520 @ 004B29F2 ->
   read as EAX on every CFG path | 004B2520 @ 004B2A8B -> read as EAX on every CFG path | 004B2520 @
   004B2ADB -> read as EAX on every CFG path */

int __cdecl st::fn_004B2390(uint param_1,int param_2,int param_3,int param_4,int *param_5,int param_6)

{
  short sVar1;
  int iVar2;
  short sVar3;
  short sVar4;
  int local_8;

  local_8 = 0;
  if ((((-1 < param_2) && (param_2 < g_worldGrid.sizeX)) && (-1 < param_3)) &&
     (param_3 < g_worldGrid.sizeY)) {
    sVar3 = (short)param_2;
    if (-1 < sVar3) {
      sVar1 = (short)param_3;
      sVar4 = (short)param_4;
      if (((((g_worldGrid.sizeX <= sVar3) || (sVar1 < 0)) ||
           ((g_worldGrid.sizeY <= sVar1 || ((sVar4 < 0 || (g_worldGrid.sizeZ <= sVar4)))))) ||
          (STGridAt3D(g_worldGrid, sVar3, sVar1, sVar4).objects[0] == nullptr)) &&
         (((((sVar3 < g_worldGrid.sizeX && (-1 < sVar1)) && (sVar1 < g_worldGrid.sizeY)) &&
           ((-1 < sVar4 && (sVar4 < g_worldGrid.sizeZ)))) &&
          (((STGridAt3D(g_pathingGrid, sVar3, sVar1, sVar4) == 0 &&
            ((local_8 = 1, param_6 != 0 && (g_visibleClass_00802A88 != nullptr)))) &&
           /* ST_CALLSITE[004B24A4]: CALL 0x004052a4; direct=004052A4 VisibleClassTy::sub_0055B1C0 */
           (iVar2 = st::fn_004052A4
                              (g_visibleClass_00802A88,param_2,param_3,param_4,param_1), iVar2 != 0)
           ))))) {
        local_8 = 0;
        *param_5 = 1;
      }
    }
    return local_8;
  }
  return 0;
}

// 004B2520 FUN_004b2520
#line 4 "decomp/ST.exe/functions/004B2520/decomp.c"
/* WARNING: Function: __alloca_probe replaced with injection: alloca_probe */
/* [STPrototypeApplier] Propagated parameter 4.
   Evidence: 00479600 -> 004B2520 @ 0047B46E; /STBoatC+0x647; MOVSX at 0047B452 establishes signed
   source width 2 | 004B2520 -> 004B2390 @ 004B25DA

   [STPrototypeApplier] Propagated parameter 1.
   Evidence: 00479600 -> 004B2520 @ 0047B46E; /STBoatC+0x6f7 */

undefined4 __cdecl
st::fn_004B2520(uint param_1,STBoatC_field_06F7State param_2,int param_3,int param_4,int param_5,
            undefined4 *param_6,undefined4 *param_7,undefined4 *param_8,int param_9,int *param_10)

{
  byte *puVar1;
  byte bVar2;
  byte bVar3;
  short sVar4;
  short sVar5;
  int iVar6;
  int uVar7;
  int iVar7;
  int iVar8;
  int iVar9;
  uint uVar10;
  uint uVar11;
  short sVar12;
  int iVar13;
  int *piVar14;
  STWorldObject *this;
  bool bVar15;
  int aiStack_138 [44];
  uint uStack_88;
  int local_68;
  int local_64;
  int local_48;
  int local_34;
  STWorldObject *local_30;
  int local_2c;
  int local_28;
  void *local_14;
  byte *puStack_10;
  undefined *puStack_c;
  uint local_8;
  puStack_c = (undefined *)&DAT_00790940;
  puStack_10 = (byte *)&st_image_0072D964;
  local_14 = ExceptionList;
  local_30 = nullptr;
  ExceptionList = &local_14;
  *param_8 = 0xffffffff;
  *param_7 = 0xffffffff;
  *param_6 = 0xffffffff;
  *param_10 = 0;
  local_48 = 1;
  uStack_88 = 0x4b2585;
  local_34 = 0;
  local_8 = 0xffffffff;

  iVar6 = st::fn_0040390E(param_1,param_3,param_4,param_5,param_10,1);
  if (iVar6 != 0) {
    aiStack_138[0] = param_3;
    aiStack_138[1] = param_4;
    aiStack_138[2] = param_5;
    local_34 = 1;
    goto cf_common_exit_004B2601;
  }
  if (((int)param_2 < 0x32) || (0x73 < (int)param_2)) {
    if ((0 < (int)param_2) && ((int)param_2 < 0x29)) {
      local_2c = *(int *)(&DAT_007dfbac + param_2 * 4);
      goto LAB_004b266b;
    }
    local_2c = 0;
    uVar11 = STPiece<0,4>(g_worldGrid);
    this = local_30;
  }
  else {
    /* ST_CALLSITE[004B2634]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    uVar7 = st::fn_004049B7((byte)param_1);
    uVar7 = (int)(byte)uVar7;
    local_2c = *(int *)(&DAT_007e3f20 + (uVar7 + param_2 * 3) * 4);
LAB_004b266b:
    uVar11 = STPiece<0,4>(g_worldGrid);
    for (iVar6 = param_3 + -8; this = local_30, iVar6 <= param_3 + 8; iVar6 = iVar6 + 1) {
      if ((-1 < iVar6) && (iVar6 < (short)uVar11)) {
        for (iVar8 = param_4 + -8; iVar8 <= param_4 + 8; iVar8 = iVar8 + 1) {
          if (((-1 < iVar8) && (iVar8 < g_worldGrid.sizeY)) &&
             (iVar13 = 0, 0 < g_worldGrid.sizeZ + -1)) {
            do {
              sVar4 = (short)iVar6;
              if ((((sVar4 < 0) || ((short)uVar11 <= sVar4)) ||
                  ((sVar5 = (short)iVar8, sVar5 < 0 ||
                   ((g_worldGrid.sizeY <= sVar5 || (sVar12 = (short)iVar13, sVar12 < 0)))))) ||
                 (g_worldGrid.sizeZ <= sVar12)) {
                this = nullptr;
              }
              else {
                this = g_worldGrid.cells
                       [(int)sVar5 * (short)uVar11 + (int)sVar12 * (int)g_worldGrid.planeStride
                        + (int)sVar4].objects[0];
              }
              if (((this != nullptr) && (st::machine_word_boundary_cast<uint>(this[1].vtable) < st::machine_word_boundary_cast<uint>((STWorldObjectVTable *)0x8)))
                 && (((g_playSystem_00802A38 == nullptr ||
                      (g_bulkInitializedRecords_008087C7[(int)this[1].vtable].field_0022 < 8)) &&
                     /* ST_CALLSITE[004B2769]: CALL dword ptr [EAX + 0x2c] */
                     (iVar7 = this->GetObjectTypeId(), uVar11 = STPiece<0,4>(g_worldGrid),
                     iVar7 == 0x6f)))) {
                bVar2 = *(byte *)&this[1].vtable;
                if (DAT_00808a8f == '\0') {
                  if (bVar2 == (byte)param_1) {
LAB_004b281d:
                    iVar7 = 0;
                  }
                  else {
                    uVar10 = param_1 & 0xff;
                    bVar3 = g_playerRelationMatrix[bVar2][uVar10];
                    if ((bVar3 == 0) && (g_playerRelationMatrix[uVar10][bVar2] == 0)) {
                      iVar7 = -2;
                    }
                    else if ((bVar3 == 1) && (g_playerRelationMatrix[uVar10][bVar2] == 0)) {
                      iVar7 = -1;
                    }
                    else if ((bVar3 == 0) && (g_playerRelationMatrix[uVar10][bVar2] == 1)) {
                      iVar7 = 1;
                    }
                    else {
                      if ((bVar3 != 1) || (g_playerRelationMatrix[uVar10][bVar2] != 1))
                      goto LAB_004b281d;
                      iVar7 = 2;
                    }
                  }
                  bVar15 = iVar7 < 0;
                }
                else {
                  bVar15 = g_bulkInitializedRecords_008087C7[param_1 & 0xff].field_0023 !=
                           g_bulkInitializedRecords_008087C7[bVar2].field_0023;
                }
                if ((bVar15) && (local_2c < *(int *)&this[0x22].field_0x8)) goto LAB_004b288e;
              }
              iVar13 = iVar13 + 1;
            } while (iVar13 < g_worldGrid.sizeZ + -1);
          }
        }
      }
    }
  }
LAB_004b288e:
  local_30 = this;
  if (local_30 == nullptr) {
    if (*param_10 != 0) {
      *param_10 = 0;
      aiStack_138[0] = param_3;
      aiStack_138[1] = param_4;
      aiStack_138[2] = param_5;
      local_34 = 1;
      goto cf_common_exit_004B2601;
    }
    local_48 = 0;
  }
  else {
    puVar1 = &local_30[0x22].field_0x8;
    *(int *)puVar1 = *(int *)puVar1 - local_2c;
    if (*(int *)puVar1 < 0) {
      *(undefined4 *)&local_30[0x22].field_0x8 = 0;
    }
    *(uint *)&local_30[0x22].field_0xc = g_playSystem_00802A38->field_00E4;
    uVar11 = STPiece<0,4>(g_worldGrid);
  }
  local_28 = 1;
  iVar6 = param_4 - param_3;
  local_64 = param_3;
  while( true ) {
    local_64 = local_64 + 1;
    local_68 = param_3 + -1;
    sVar4 = g_worldGrid.sizeY;
    if (g_worldGrid.sizeY < (short)uVar11) {
      sVar4 = (short)uVar11;
    }
    if (sVar4 <= local_28) break;
    iVar8 = 0;
    if (0 < g_worldGrid.sizeZ + -1) {
      do {
        if (local_68 <= local_64) {
          piVar14 = aiStack_138 + local_34 * 3;
          iVar13 = local_68;
          do {
            if ((-1 < iVar13) && (iVar13 < (short)uVar11)) {
              iVar7 = local_68 + iVar6;
              if ((-1 < iVar7) &&
                 ((iVar7 < g_worldGrid.sizeY &&

                  (iVar9 = st::fn_0040390E(param_1,iVar13,iVar7,iVar8,param_10,local_48),
                  uVar11 = STPiece<0,4>(g_worldGrid), iVar9 != 0)))) {
                *piVar14 = iVar13;
                piVar14[1] = iVar7;
                piVar14[2] = iVar8;
                local_34 = local_34 + 1;
                piVar14 = piVar14 + 3;
                if (0xe < local_34) goto cf_common_exit_004B2601;
              }
              iVar7 = local_64 + iVar6;
              if (((-1 < iVar7) && (iVar7 < g_worldGrid.sizeY)) &&

                 (iVar9 = st::fn_0040390E(param_1,iVar13,iVar7,iVar8,param_10,local_48),
                 uVar11 = STPiece<0,4>(g_worldGrid), iVar9 != 0)) {
                *piVar14 = iVar13;
                piVar14[1] = iVar7;
                piVar14[2] = iVar8;
                local_34 = local_34 + 1;
                piVar14 = piVar14 + 3;
                if (0xe < local_34) goto cf_common_exit_004B2601;
              }
            }
            iVar13 = iVar13 + 1;
          } while (iVar13 <= local_64);
        }
        iVar13 = iVar6 + 1 + local_68;
        iVar7 = iVar6 + -1 + local_64;
        if (iVar13 <= iVar7) {
          piVar14 = aiStack_138 + local_34 * 3;
          do {
            if ((-1 < iVar13) && (iVar13 < g_worldGrid.sizeY)) {
              if ((-1 < local_68) &&
                 ((local_68 < (short)uVar11 &&

                  (iVar9 = st::fn_0040390E(param_1,local_68,iVar13,iVar8,param_10,local_48),
                  uVar11 = STPiece<0,4>(g_worldGrid), iVar9 != 0)))) {
                *piVar14 = local_68;
                piVar14[1] = iVar13;
                piVar14[2] = iVar8;
                local_34 = local_34 + 1;
                piVar14 = piVar14 + 3;
                if (0xe < local_34) goto cf_common_exit_004B2601;
              }
              if (((-1 < local_64) && (local_64 < (short)uVar11)) &&

                 (iVar9 = st::fn_0040390E(param_1,local_64,iVar13,iVar8,param_10,local_48),
                 uVar11 = STPiece<0,4>(g_worldGrid), iVar9 != 0)) {
                *piVar14 = local_64;
                piVar14[1] = iVar13;
                piVar14[2] = iVar8;
                local_34 = local_34 + 1;
                piVar14 = piVar14 + 3;
                if (0xe < local_34) goto cf_common_exit_004B2601;
              }
            }
            iVar13 = iVar13 + 1;
          } while (iVar13 <= iVar7);
        }
        iVar8 = iVar8 + 1;
      } while (iVar8 < g_worldGrid.sizeZ + -1);
    }
    local_28 = local_28 + 1;
    param_3 = local_68;
  }
cf_common_exit_004B2601:
  if (local_34 != 0) {
    if (local_34 < 2) {
      local_34 = 0;
    }
    else {
      local_34 = param_9 % local_34;
    }
    *param_6 = aiStack_138[local_34 * 3];
    *param_7 = aiStack_138[local_34 * 3 + 1];
    *param_8 = aiStack_138[local_34 * 3 + 2];
  }
  ExceptionList = local_14;
  return 0;
}

// 004B2D10 FUN_004b2d10
#line 4 "decomp/ST.exe/functions/004B2D10/decomp.c"
undefined4 __cdecl st::fn_004B2D10(byte param_1,int param_2,int param_3,int param_4)

{
  byte bVar1;
  char cVar2;
  STWorldObject *this;
  uint uVar3;
  uint uVar5;
  int uVar4;
  int iVar6;
  int iVar7;
  int iVar8;
  bool bVar9;
  int local_34;
  int local_30;
  int local_2c;
  int local_24;
  int local_20;
  int local_1c;
  int local_18;
  int local_14;
  int local_10;
  int local_c;

  if ((param_2 < 0x32) || (0x73 < param_2)) {
    if (param_2 < 1) {
      return 0;
    }
    if (0x28 < param_2) {
      return 0;
    }
    local_24 = *(int *)(&DAT_007dfbac + param_2 * 4);
  }
  else {
    /* ST_CALLSITE[004B2D32]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    uVar4 = st::fn_004049B7(param_1);
    uVar4 = (int)(byte)uVar4;
    local_24 = *(int *)(&DAT_007e3f20 + (uVar4 + param_2 * 3) * 4);
  }
  local_34 = 0;
  if (DAT_007951b0 / 0xc9 < 1) {
    return 0;
  }
  local_c = param_3;
  local_10 = 0;
  local_20 = 0;
  local_1c = 0;
  local_18 = 0;
  local_14 = 0;
  do {
    local_30 = 0;
    if (0 < local_10) {
      do {
        if (local_30 < local_34 * 2) {
          iVar8 = (local_30 - local_34) + param_3;
          /* ST_PSEUDO[stack_slot_reuse]: compiler reused a dead incoming argument slot; split the post-write lifetime into a local variable */
          param_2 = (param_4 - param_3) + local_c;
        }
        else if (local_30 < local_14) {
          iVar8 = param_3 + local_34;
          param_2 = local_30 + local_34 * -3 + param_4;
        }
        else {
          if (local_30 < local_18) {
            iVar8 = (local_1c - local_30) + param_3;
            iVar7 = local_34;
          }
          else {
            iVar7 = local_20 - local_30;
            iVar8 = local_c;
          }
          param_2 = iVar7 + param_4;
        }
        if (((((-1 < iVar8) && (iVar8 < g_worldGrid.sizeX)) && (-1 < param_2)) &&
            ((param_2 < g_worldGrid.sizeY &&

             (iVar6 = st::fn_006ACED8(param_3,param_4,iVar8,param_2), iVar6 <= DAT_007951b0 / 0xc9))))
           && (local_2c = 0, 0 < g_worldGrid.sizeZ)) {
          do {
            this = STGridAt3D(g_worldGrid, iVar8, param_2, local_2c).
                   objects[0];
            if ((((this != nullptr) && (st::machine_word_boundary_cast<uint>(this[1].vtable) < st::machine_word_boundary_cast<uint>((STWorldObjectVTable *)0x8)))
                && ((g_playSystem_00802A38 == nullptr ||
                    (g_bulkInitializedRecords_008087C7[(int)this[1].vtable].field_0022 < 8)))) &&
               /* ST_CALLSITE[004B2EE8]: CALL dword ptr [EAX + 0x2c] */
               (iVar7 = this->GetObjectTypeId(), iVar7 == 0x73)) {
              bVar1 = *(byte *)&this[1].vtable;
              if (g_app_00806728->field_146F == '\0') {
                if (bVar1 == param_1) {
LAB_004b2fd4:
                  iVar7 = 0;
                }
                else {
                  uVar3 = (uint)bVar1;
                  uVar5 = (uint)param_1;
                  cVar2 = (&g_app_00806728->field_0x142f)[uVar5 + uVar3 * 8];
                  if ((cVar2 == '\0') &&
                     ((&g_app_00806728->field_0x142f)[uVar3 + uVar5 * 8] == '\0')) {
                    iVar7 = -2;
                  }
                  else if ((cVar2 == '\x01') &&
                          ((&g_app_00806728->field_0x142f)[uVar3 + uVar5 * 8] == '\0')) {
                    iVar7 = -1;
                  }
                  else if ((cVar2 == '\0') &&
                          ((&g_app_00806728->field_0x142f)[uVar3 + uVar5 * 8] == '\x01')) {
                    iVar7 = 1;
                  }
                  else {
                    if ((cVar2 != '\x01') ||
                       ((&g_app_00806728->field_0x142f)[uVar3 + uVar5 * 8] != '\x01'))
                    goto LAB_004b2fd4;
                    iVar7 = 2;
                  }
                }
                bVar9 = iVar7 < 0;
              }
              else {
                bVar9 = (&g_app_00806728->field_0x11ca)[(uint)param_1 * 0x51] !=
                        (&g_app_00806728->field_0x11ca)[(uint)bVar1 * 0x51];
              }
              if ((bVar9) && (local_24 <= *(int *)&this[0x22].field_0x8)) {
                local_24 = *(int *)&this[0x22].field_0x8 - local_24;
                *(int *)&this[0x22].field_0x8 = local_24;
                if (local_24 < 0) {
                  *(undefined4 *)&this[0x22].field_0x8 = 0;
                }
                *(uint *)&this[0x22].field_0xc = g_playSystem_00802A38->field_00E4;
                return 1;
              }
            }
            local_2c = local_2c + 1;
          } while (local_2c < g_worldGrid.sizeZ);
        }
        local_30 = local_30 + 1;
      } while (local_30 < local_10);
    }
    local_14 = local_14 + 4;
    local_1c = local_1c + 5;
    local_34 = local_34 + 1;
    local_18 = local_18 + 6;
    local_c = local_c + -1;
    local_10 = local_10 + 8;
    local_20 = local_20 + 7;
    if (DAT_007951b0 / 0xc9 <= local_34) {
      return 0;
    }
  } while( true );
}

// 004B31C0 FUN_004b31c0
#line 4 "decomp/ST.exe/functions/004B31C0/decomp.c"
undefined4 __cdecl st::fn_004B31C0(RecoveredRecord_004B31C0_F3AB8C37 *param_1,int param_2)

{
  RecoveredRecord_004B31C0_F3AB8C37 *pRVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  DArrayOf_STGameObjCPtr *array;
  int iVar5;
  uint index;
  AnonShape_004B31C0_DBC5A6CD *local_c;
  int local_8;

  pRVar1 = param_1;
  iVar5 = 0;
  local_8 = 0;

  iVar2 = st::fn_00402815(param_1);
  if (iVar2 == 0) {
    return 0;
  }
  if (g_array_007FA170 != nullptr) {
    g_array_007FA170->iteratorIndex = 0;

    iVar3 = st::fn_006B1190(g_array_007FA170,reinterpret_cast<byte *>(&local_c));
    iVar4 = param_2;
    while (-1 < iVar3) {
      if ((((local_c != nullptr) &&
           ((RecoveredRecord_004B31C0_F3AB8C37 *)local_c->field_0024 == pRVar1)) &&
          ((iVar4 == 0 || (local_c->field_0018 != iVar4)))) &&
         ((((local_c->field_02EC == 3 || (local_c->field_02A0 != 0)) || (local_c->field_02E0 != 0))
          || (local_c->field_02DC != 0)))) {
        local_8 = local_8 + 1;
      }

      iVar3 = st::fn_006B1190(g_array_007FA170,reinterpret_cast<byte *>(&local_c));
      iVar5 = local_8;
    }
    if (DAT_00808a97 <= (uint)(ushort)g_packedRecords_A62x8[(int)pRVar1].field4_0xd + iVar5) {
      return 0;
    }
  }
  array = g_packedRecords_A62x8[(int)pRVar1].field3_0x9;
  if (array != nullptr) {
    index = 0;
    if (array->count != 0) {
      do {

        st::fn_006ACC70(reinterpret_cast<DArrayTy *>(array),index,&param_1);
        if (((param_1 != nullptr) &&
            /* ST_CALLSITE[004B32C7]: CALL dword ptr [EDX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
            ((((iVar4 = STStructuralVirtualCall<undefined4>(param_1, 0x2C), iVar4 == 0x32 ||
               /* ST_CALLSITE[004B32D4]: CALL dword ptr [EAX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
               (iVar4 = STStructuralVirtualCall<undefined4>(param_1, 0x2C), iVar4 == 0x40)) ||
              /* ST_CALLSITE[004B32E1]: CALL dword ptr [EDX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
              ((iVar4 = STStructuralVirtualCall<undefined4>(param_1, 0x2C), iVar4 == 0x49 ||
               /* ST_CALLSITE[004B32EE]: CALL dword ptr [EAX + 0x2c]; [STIndirectCallsiteApplier] exact slot 0x2C; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
               (iVar4 = STStructuralVirtualCall<undefined4>(param_1, 0x2C), iVar4 == 0x5c)))) &&
             (((param_1->field_0361 == 1 && (iVar4 = *(int *)&param_1[1].field_0x16b, iVar4 != 0))
              && (iVar4 != 1)))))) && (iVar4 != 2)) {
          iVar5 = iVar5 + 1;
        }
        array = g_packedRecords_A62x8[(int)pRVar1].field3_0x9;
        index = index + 1;
      } while (index < array->count);
    }
    if (DAT_00808a97 <= (uint)(ushort)g_packedRecords_A62x8[(int)pRVar1].field4_0xd + iVar5) {
      return 0;
    }
  }
  return 1;
}

// 004B6D20 FUN_004b6d20
#line 4 "decomp/ST.exe/functions/004B6D20/decomp.c"
/* [STAbiConsistencyApplier] machine_parameter_pointer_role target=parameter:0: parameter=/void *32
   Evidence: generic machine-word parameter reaches only unscaled address bases: direct_reads=1,
   pointer_dereferences=3, scalar_uses=0; sites=004B6D2B dereference: MOV AL,byte ptr [ESI + 0x24] |
   004B6D34 dereference: MOV ECX,dword ptr [ESI + 0x10] | 004B6D37 dereference: MOV EAX,dword ptr
   [ESI + 0x24] */

undefined4 __fastcall st::fn_004B6D20(void *param_1)

{
  /* ST_PSEUDO[unresolved_register_input]: candidate live-in register: verify boundary, SEH/setjmp ABI, or convention */
  undefined4 in_EAX;


  /* ST_PSEUDO[unresolved_register_input]: candidate live-in register: verify boundary, SEH/setjmp ABI, or convention */
  st::fn_00404106(g_allPlayers_007FA174,
                     STReplaceLowByte(st::storage_bit_cast<uint32_t>(static_cast<uint32_t>(in_EAX)), (uint8_t)(STField<undefined1>(param_1,0x24))),0x28);
  /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
  if (STField<uint>(param_1,0x24) == (uint)*(byte *)(STField<int>(param_1,0x10) + 0x112d)) {
    /* ST_CALLSITE[004B6D4D]: CALL 0x00404b8d; direct=00404B8D STAllPlayersC::sub_004D8B70 */
    st::fn_00404B8D(g_allPlayers_007FA174,(char)STField<uint>(param_1,0x24));
  }
  return 0;
}

// 004B6D70 FUN_004b6d70
#line 4 "decomp/ST.exe/functions/004B6D70/decomp.c"
/* [STAbiConsistencyApplier] machine_parameter_pointer_role target=parameter:0: parameter=/void *32
   Evidence: generic machine-word parameter reaches only unscaled address bases: direct_reads=1,
   pointer_dereferences=7, scalar_uses=0; sites=004B6D73 dereference: MOV EAX,dword ptr [ESI + 0x24]
   | 004B6D76 dereference: MOV ECX,dword ptr [ESI + 0x23d] | 004B6D8D dereference: MOV CL,byte ptr
   [ESI + 0x24] | 004B6D92 dereference: MOV EAX,dword ptr [ESI + 0x235] | 004B6DC3 dereference: MOV
   DL,byte ptr [ESI + 0x24] | 004B6DD4 dereference: MOV EAX,dword ptr [ESI + 0x10] | 004B6DDF
   dereference: MOV EAX,dword ptr [ESI + 0x24] */

undefined4 __fastcall st::fn_004B6D70(void *param_1,undefined4 param_2)

{
  int iVar1;
  byte bVar2;
  byte bVar3;
  /* ST_PSEUDO[call_clobber_piece]: candidate volatile-register merge after CALL: split the partial-register lifetime */
  undefined4 extraout_EDX;

  if (STField<int>(param_1,0x24) != STField<int>(param_1,0x23d)) {
    /* ST_CALLSITE[004B6D88]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    bVar2 = st::fn_004049B7((char)STField<int>(param_1,0x23d));
    iVar1 = STField<int>(param_1,0x235);
    /* ST_CALLSITE[004B6DAD]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    bVar3 = st::fn_004049B7(STField<char>(param_1,0x24));
    /* ST_PSEUDO[call_clobber_piece]: candidate volatile-register merge after CALL: split the partial-register lifetime */
    param_2 = extraout_EDX;
    if ((&DAT_007e1984)[(uint)bVar3 + (iVar1 * 3 + (uint)bVar2) * 3] == '\0') {
      return 0;
    }
  }

  st::fn_00401C30(g_allPlayers_007FA174,
                     STReplaceLowByte(st::storage_bit_cast<uint32_t>(static_cast<uint32_t>(param_2)), (uint8_t)(STField<undefined1>(param_1,0x24))),0x28);
  /* ST_PSEUDO[raw_pointer_offset]: candidate structure field after proof; otherwise retain buffer arithmetic */
  if (STField<uint>(param_1,0x24) == (uint)*(byte *)(STField<int>(param_1,0x10) + 0x112d)) {
    /* ST_CALLSITE[004B6DEF]: CALL 0x00404b8d; direct=00404B8D STAllPlayersC::sub_004D8B70 */
    st::fn_00404B8D(g_allPlayers_007FA174,(char)STField<uint>(param_1,0x24));
  }
  return 0;
}

// 004B6E30 FUN_004b6e30
#line 4 "decomp/ST.exe/functions/004B6E30/decomp.c"
/* [STSwitchEnumApplier] Switch target param_2 uses
   /SubmarineTitans/Recovered/Enums/Global_sub_004B6E30_param_2Enum. Cases:
   CASE_0=0;CASE_1=1;CASE_2=2;CASE_3=3;CASE_4=4;CASE_5=5 */

undefined4 __thiscall st::fn_004B6E30(void *this,int param_1,Global_sub_004B6E30_param_2Enum param_2)

{
  int iVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  int *piVar5;

  switch(param_2) {
  case CASE_0:
    iVar4 = 0;
    break;
  case CASE_1:
    iVar4 = 1;
    break;
  case CASE_2:
    iVar4 = 2;
    break;
  case CASE_3:
    iVar4 = 3;
    break;
  case CASE_4:
    iVar4 = 4;
    break;
  case CASE_5:
    iVar4 = 5;
    break;
  default:
    iVar4 = -1;
  }
  if (param_1 != 1) {
    return 0;
  }
  iVar4 = iVar4 * 4;
  /* ST_PSEUDO[flattened_global_record_array]: expected typedRecordArray[index].field after inferred base/stride proof */
  iVar3 = STField<int>(this,0x24) * 0xa62;
  if (*(int *)(iVar4 + 0x7f579a + iVar3) == 0) {
    iVar2 = 0;
    piVar5 = reinterpret_cast<int *>(&g_packedRecords_A62x8[STField<int>(this,0x24)].field1942_0x97a);
    iVar1 = 6;
    do {
      if (iVar2 < *piVar5) {
        iVar2 = *piVar5;
      }
      piVar5 = piVar5 + 1;
      iVar1 = iVar1 + -1;
    } while (iVar1 != 0);
    if ((-1 < iVar2) && (iVar2 < 6)) {
      iVar2 = iVar2 + 1;
      *(int *)(iVar4 + 0x7f579a + iVar3) = iVar2;
    }
  }
  else {
    iVar3 = 0;
    do {
      /* ST_PSEUDO[flattened_global_record_array]: expected typedRecordArray[index].field after inferred base/stride proof */
      iVar1 = STField<int>(this,0x24) * 0xa62;
      iVar2 = *(int *)(iVar3 + 0x7f579a + iVar1);
      if (*(int *)(iVar4 + 0x7f579a + iVar1) < iVar2) {
        *(int *)(iVar3 + 0x7f579a + iVar1) = iVar2 + -1;
      }
      iVar3 = iVar3 + 4;
    } while (iVar3 < 0x18);
    iVar2 = STField<int>(this,0x24);
    *(undefined4 *)(iVar4 + STRecordByteAddress(g_packedRecords_A62x8, iVar2, 0x97A)) = 0;
  }
  /* ST_CALLSITE[004B6F30]: CALL 0x00401893; direct=00401893 STAllPlayersC::sub_004B7750 */
  st::fn_00401893
            (g_allPlayers_007FA174,
             STReplaceLowByte(st::storage_bit_cast<uint32_t>(static_cast<uint32_t>(iVar2)), (uint8_t)(STField<undefined1>(this,0x24))));
  return 0;
}

// 004B6FC0 FUN_004b6fc0
#line 4 "decomp/ST.exe/functions/004B6FC0/decomp.c"
undefined4 __stdcall st::fn_004B6FC0(char param_1)

{
  DArrayTy *pDVar1;

  memset(&g_packedRecords_A62x8[param_1].field1942_0x97a, 0, 0x18); /* compiler bulk-zero initialization */
  pDVar1 = st::fn_006AE290(nullptr,0x14,0xc,0x14);
  g_packedRecords_A62x8[param_1].field1948_0x992 = pDVar1;
  return 0;
}

// 004B7030 FUN_004b7030
#line 1 "decomp/ST.exe/functions/004B7030/decomp.c"

/* [STPrototypeApplier] Propagated return.
   Evidence: 004B7030 returns zeroed full register at 004B7064 @ 004B7068 */

uint __stdcall st::fn_004B7030(char param_1)

{
  if (g_packedRecords_A62x8[param_1].field1948_0x992 != nullptr) {
    st::fn_006AE110(g_packedRecords_A62x8[param_1].field1948_0x992);
    g_packedRecords_A62x8[param_1].field1948_0x992 = nullptr;
  }
  return 0;
}

// 004B7080 FUN_004b7080
#line 4 "decomp/ST.exe/functions/004B7080/decomp.c"
/* [STPrototypeRepairApplier] Propagated parameter 0.
   Evidence: 004CCC10 -> 004B7080 @ 004CCEF1 | 00522810 -> 004B7080 @ 00522AFA | 00652810 ->
   004B7080 @ 0065555A
   [STAbiConsistencyApplier] ecx_context_register target=function:-1: prototype=int __stdcall
   FUN_004b7080(STAllPlayersC * context, uint param_2, int param_3) previous_return_type=/int
   Evidence: incoming ECX reaches only unadjusted __thiscall receivers of /STAllPlayersC;
   receiver_calls=1; exact RET purge=8 matches declared stack bytes=8; sites=004B70B3 ->
   STAllPlayersC::sub_004B7750 receiver=/STAllPlayersC */

int __stdcall st::fn_004B7080(STAllPlayersC *context,uint param_2,int param_3)

{
  g_packedRecords_A62x8[(char)param_2].field1940_0x972 =
       g_packedRecords_A62x8[(char)param_2].field1940_0x972 + param_3;
  if (param_3 != 0) {
    /* ST_CALLSITE[004B70B3]: CALL 0x00401893; direct=00401893 STAllPlayersC::sub_004B7750 */
    st::fn_00401893(context,param_2);
  }
  return g_packedRecords_A62x8[(char)param_2].field1940_0x972;
}

// 004B70D0 FUN_004b70d0
#line 4 "decomp/ST.exe/functions/004B70D0/decomp.c"
/* [STPrototypeRepairApplier] Propagated parameter 0.
   Evidence: 004B6D70 -> 004B70D0 @ 004B6DCF | 004CCAD0 -> 004B70D0 @ 004CCB19 | 00652810 ->
   004B70D0 @ 00655571
   [STAbiConsistencyApplier] ecx_context_register target=function:-1: prototype=int __stdcall
   FUN_004b70d0(STAllPlayersC * context, uint param_2, int param_3) previous_return_type=/int
   Evidence: incoming ECX reaches only unadjusted __thiscall receivers of /STAllPlayersC;
   receiver_calls=1; exact RET purge=8 matches declared stack bytes=8; sites=004B710B ->
   STAllPlayersC::sub_004B7750 receiver=/STAllPlayersC */

int __stdcall st::fn_004B70D0(STAllPlayersC *context,uint param_2,int param_3)

{
  uint *puVar1;
  int iVar2;

  puVar1 = &g_packedRecords_A62x8[(char)param_2].field1940_0x972;
  iVar2 = g_packedRecords_A62x8[(char)param_2].field1940_0x972 - param_3;
  *puVar1 = iVar2;
  if (iVar2 < 0) {
    *puVar1 = 0;
  }
  if (param_3 != 0) {
    /* ST_CALLSITE[004B710B]: CALL 0x00401893; direct=00401893 STAllPlayersC::sub_004B7750 */
    st::fn_00401893(context,param_2);
  }
  return *puVar1;
}

// 004B7140 FUN_004b7140
#line 4 "decomp/ST.exe/functions/004B7140/decomp.c"
/* [STAbiConsistencyApplier] ecx_context_register target=function:-1: prototype=int __stdcall
   FUN_004b7140(STAllPlayersC * context, undefined4 param_2, int param_3) previous_return_type=/int
   Evidence: incoming ECX reaches only unadjusted __thiscall receivers of /STAllPlayersC;
   receiver_calls=2; exact RET purge=8 matches declared stack bytes=8; sites=004B716F ->
   STAllPlayersC::sub_004B7750 receiver=/STAllPlayersC | 004B7186 -> STAllPlayersC::sub_004D8B70
   receiver=/STAllPlayersC */

int __stdcall st::fn_004B7140(STAllPlayersC *context,uint param_2,int param_3)

{
  char cVar1;

  cVar1 = (char)param_2;
  g_packedRecords_A62x8[cVar1].field1940_0x972 = param_3;
  if (param_3 != 0) {
    /* ST_CALLSITE[004B716F]: CALL 0x00401893; direct=00401893 STAllPlayersC::sub_004B7750 */
    st::fn_00401893(context,param_2);
  }
  if ((int)cVar1 == (uint)DAT_0080874d) {
    /* ST_CALLSITE[004B7186]: CALL 0x00404b8d; direct=00404B8D STAllPlayersC::sub_004D8B70 */
    st::fn_00404B8D(context,cVar1);
  }
  return g_packedRecords_A62x8[cVar1].field1940_0x972;
}

// 004B71C0 FUN_004b71c0
#line 1 "decomp/ST.exe/functions/004B71C0/decomp.c"

/* [STAbiConsistencyApplier] full_eax_return target=return:-1: return=/int Evidence: all observed
   callers consume full EAX (7), none consume AL/AX, and every RET path defines full EAX; generic
   void/unsized transport requires at least two callers; sites=004B7750 @ 004B7799 -> read as EAX on
   every CFG path | 004B7750 @ 004B7883 -> read as EAX on every CFG path | 004B7750 @ 004B78E7 ->
   read as EAX on every CFG path | 004B7750 @ 004B7926 -> read as EAX on every CFG path | 004B79C0 @
   004B79D9 -> read as EAX on every CFG path | 00677700 @ 00677766 -> read as EAX on every CFG path
   | 0067A390 @ 0067A3F1 -> read as EAX on every CFG path */

int __stdcall st::fn_004B71C0(char param_1)

{
  return g_packedRecords_A62x8[param_1].field1940_0x972;
}

// 004B71F0 FUN_004b71f0
#line 4 "decomp/ST.exe/functions/004B71F0/decomp.c"
/* [STAbiConsistencyApplier] ecx_context_register target=function:-1: prototype=int __stdcall
   FUN_004b71f0(STAllPlayersC * context, undefined4 param_2, int param_3) previous_return_type=/int
   Evidence: incoming ECX reaches only unadjusted __thiscall receivers of /STAllPlayersC;
   receiver_calls=1; exact RET purge=8 matches declared stack bytes=8; sites=004B7223 ->
   STAllPlayersC::sub_004B7750 receiver=/STAllPlayersC

   [STPrototypeApplier] Propagated parameter 1.
   Evidence: 004B76D0 -> 004B71F0 @ 004B76E8; STAllPlayersC::sub_004B76D0 parameter param_1 */

int __stdcall st::fn_004B71F0(STAllPlayersC *context,uint param_2,int param_3)

{
  g_packedRecords_A62x8[(char)param_2].field1941_0x976 =
       g_packedRecords_A62x8[(char)param_2].field1941_0x976 + param_3;
  if (param_3 != 0) {
    /* ST_CALLSITE[004B7223]: CALL 0x00401893; direct=00401893 STAllPlayersC::sub_004B7750 */
    st::fn_00401893(context,param_2);
  }
  return g_packedRecords_A62x8[(char)param_2].field1941_0x976;
}

// 004B7240 FUN_004b7240
#line 4 "decomp/ST.exe/functions/004B7240/decomp.c"
/* [STAbiConsistencyApplier] ecx_context_register target=function:-1: prototype=int __stdcall
   FUN_004b7240(STAllPlayersC * context, undefined4 param_2, int param_3) previous_return_type=/int
   Evidence: incoming ECX reaches only unadjusted __thiscall receivers of /STAllPlayersC;
   receiver_calls=1; exact RET purge=8 matches declared stack bytes=8; sites=004B727B ->
   STAllPlayersC::sub_004B7750 receiver=/STAllPlayersC

   [STPrototypeApplier] Propagated parameter 1.
   Evidence: 004B7710 -> 004B7240 @ 004B7728; STAllPlayersC::sub_004B7710 parameter param_1 */

int __stdcall st::fn_004B7240(STAllPlayersC *context,uint param_2,int param_3)

{
  uint *puVar1;
  int iVar2;

  puVar1 = &g_packedRecords_A62x8[(char)param_2].field1941_0x976;
  iVar2 = g_packedRecords_A62x8[(char)param_2].field1941_0x976 - param_3;
  *puVar1 = iVar2;
  if (iVar2 < 0) {
    *puVar1 = 0;
  }
  if (param_3 != 0) {
    /* ST_CALLSITE[004B727B]: CALL 0x00401893; direct=00401893 STAllPlayersC::sub_004B7750 */
    st::fn_00401893(context,param_2);
  }
  return *puVar1;
}

// 004B72B0 FUN_004b72b0
#line 1 "decomp/ST.exe/functions/004B72B0/decomp.c"

/* [STAbiConsistencyApplier] full_eax_return target=return:-1: return=/int Evidence: all observed
   callers consume full EAX (4), none consume AL/AX, and every RET path defines full EAX; generic
   void/unsized transport requires at least two callers; sites=004B7750 @ 004B778C -> read as EAX on
   every CFG path | 004B79C0 @ 004B79CF -> read as EAX on every CFG path | 00677700 @ 00677758 ->
   read as EAX on every CFG path | 0067A390 @ 0067A405 -> read as EAX on every CFG path */

int __stdcall st::fn_004B72B0(char param_1)

{
  return g_packedRecords_A62x8[param_1].field1941_0x976;
}

// 004B72E0 FUN_004b72e0
#line 1 "decomp/ST.exe/functions/004B72E0/decomp.c"

/* [STAbiConsistencyApplier] full_eax_return target=return:-1: return=/int Evidence: all observed
   callers consume full EAX (7), none consume AL/AX, and every RET path defines full EAX; generic
   void/unsized transport requires at least two callers; sites=004B76D0 @ 004B76DF -> read as EAX on
   every CFG path | 004B7710 @ 004B771F -> read as EAX on every CFG path | 004B7750 @ 004B7811 ->
   read as EAX on every CFG path | 004C84C0 @ 004C886B -> read as EAX on every CFG path | 004DDD50 @
   004DDE49 -> read as EAX on every CFG path | 004E2340 @ 004E23B3 -> read as EAX on every CFG path
   | 004E2340 @ 004E2436 -> read as EAX on every CFG path */

int __stdcall st::fn_004B72E0(char param_1,int param_2)

{
  byte bVar1;
  int iVar2;

  iVar2 = 0;
  if ((0x31 < param_2) && (param_2 < 0x74)) {
    /* ST_CALLSITE[004B72FD]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    bVar1 = st::fn_004049B7(param_1);
    return *(int *)(&DAT_007e0c04 + ((uint)bVar1 + param_2 * 3) * 4);
  }
  if (param_2 == 0x78) {
    iVar2 = 2;
  }
  return iVar2;
}

// 004B7350 FUN_004b7350
#line 4 "decomp/ST.exe/functions/004B7350/decomp.c"
/* [STSwitchEnumApplier] Switch target param_2 uses
   /SubmarineTitans/Recovered/Enums/Global_sub_004B7350_param_2Enum. Cases:
   CASE_32=50;CASE_33=51;CASE_34=52;CASE_35=53;CASE_36=54;CASE_37=55;CASE_38=56;CASE_39=57;CASE_3A=58;CASE_3B=59;CASE_3C=60;CASE_3D=61;CASE_3E=62;CASE_3F=63;CASE_40=64;CASE_41=65;CASE_42=66;CASE_43=67;CASE_44=68;CASE_45=69;CASE_46=70;CASE_47=71;CASE_48=72;CASE_49=73;CASE_4A=74;CASE_4B=75;CASE_4C=76;CASE_4D=77;CASE_4E=78;CASE_4F=79;CASE_50=80;CASE_51=81;CASE_52=82;CASE_53=83;CASE_54=84;CASE_55=85;CASE_56=86;CASE_57=87;CASE_58=88;CASE_59=89;CASE_5A=90;CASE_5B=91;CASE_5C=92;CASE_5D=93;CASE_5E=94;CASE_5F=95;CASE_60=96;CASE_61=97;CASE_62=98;CASE_63=99;CASE_64=100;CASE_65=101;CASE_66=102;CASE_67=103;CASE_68=104;CASE_69=105;CASE_6A=106;CASE_6B=107;CASE_6C=108;CASE_6D=109;CASE_6E=110;CASE_6F=111;CASE_70=112;CASE_71=113;CASE_72=114;CASE_73=115;CASE_78=120

   [STPrototypeApplier] Propagated parameter 0.
   Evidence: 004B7750 -> 004B7350 @ 004B7836; FUN_004b7750 parameter param_1 */

undefined4 __stdcall st::fn_004B7350(uint param_1,Global_sub_004B7350_param_2Enum param_2)

{
  uint uVar1;
  uVar1 = 0xffffffff;
  switch(param_2) {
  case CASE_32:
  case CASE_40:
  case CASE_49:
    return 0;
  case CASE_33:
    return 4;
  case CASE_34:
  case CASE_44:
  case CASE_48:
  case CASE_4E:
    return 2;
  case CASE_35:
    return 3;
  case CASE_36:
  case CASE_38:
  case CASE_39:
  case CASE_3A:
  case CASE_3B:
  case CASE_3C:
  case CASE_3D:
  case CASE_3E:
  case CASE_3F:
  case CASE_41:
  case CASE_42:
  case CASE_46:
  case CASE_47:
  case CASE_4A:
  case CASE_4B:
  case CASE_4F:
  case CASE_50:
  case CASE_51:
  case CASE_53:
  case CASE_54:
  case CASE_55:
  case CASE_56:
  case CASE_57:
  case CASE_58:
  case CASE_59:
  case CASE_5A:
  case CASE_5B:
  case CASE_5C:
  case CASE_5D:
  case CASE_5E:
  case CASE_5F:
  case CASE_60:
  case CASE_61:
  case CASE_62:
  case CASE_63:
  case CASE_64:
  case CASE_65:
  case CASE_66:
  case CASE_67:
  case CASE_68:
  case CASE_69:
  case CASE_6A:
  case CASE_6B:
  case CASE_6C:
  case CASE_6D:
  case CASE_6E:
  case CASE_6F:
  case CASE_70:
  case CASE_71:
  case CASE_72:
  case CASE_73:
    return 0xffffffff;
  case CASE_37:
  case CASE_43:
  case CASE_45:
  case CASE_4C:
  case CASE_4D:
  case CASE_52:
    return 5;
  case CASE_78:
    uVar1 = 1;
  }
  return uVar1;
}

// 004B7520 FUN_004b7520
#line 1 "decomp/ST.exe/functions/004B7520/decomp.c"

/* [STSwitchEnumApplier] Switch target param_2 uses
   /SubmarineTitans/Recovered/Enums/Global_sub_004B7520_param_2Enum. Cases:
   CASE_32=50;CASE_33=51;CASE_34=52;CASE_35=53;CASE_36=54;CASE_37=55;CASE_38=56;CASE_39=57;CASE_3A=58;CASE_3B=59;CASE_3C=60;CASE_3D=61;CASE_3E=62;CASE_3F=63;CASE_40=64;CASE_41=65;CASE_42=66;CASE_43=67;CASE_44=68;CASE_45=69;CASE_46=70;CASE_47=71;CASE_48=72;CASE_49=73;CASE_4A=74;CASE_4B=75;CASE_4C=76;CASE_4D=77;CASE_4E=78;CASE_4F=79;CASE_50=80;CASE_51=81;CASE_52=82;CASE_53=83;CASE_54=84;CASE_55=85;CASE_56=86;CASE_57=87;CASE_58=88;CASE_59=89;CASE_5A=90;CASE_5B=91;CASE_5C=92;CASE_5D=93;CASE_5E=94;CASE_5F=95;CASE_60=96;CASE_61=97;CASE_62=98;CASE_63=99;CASE_64=100;CASE_65=101;CASE_66=102;CASE_67=103;CASE_68=104;CASE_69=105;CASE_6A=106;CASE_6B=107;CASE_6C=108;CASE_6D=109;CASE_6E=110;CASE_6F=111;CASE_70=112;CASE_71=113;CASE_72=114;CASE_73=115;CASE_78=120

   [STPrototypeApplier] Propagated parameter 0.
   Evidence: 004D11D0 -> 004B7520 @ 004D2278 | 004D2760 -> 004B7520 @ 004D2828 | 004D32C0 ->
   004B7520 @ 004D38EA | 004D32C0 -> 004B7520 @ 004D43D5

   [STReturnSemanticsApplier] machine_word_predicate.
   Evidence: every reachable RET is immediately dominated by an exact full-EAX definition of 0 or 1,
   and at least two resolved callers consume the machine word; machine CFG audit: used=5, ignored=0,
   unknown=0 */

int __stdcall st::fn_004B7520(uint param_1,Global_sub_004B7520_param_2Enum param_2)

{
  switch(param_2) {
  case CASE_32:
  case CASE_33:
  case CASE_34:
  case CASE_35:
  case CASE_36:
  case CASE_37:
  case CASE_3B:
  case CASE_3C:
  case CASE_3D:
  case CASE_3E:
  case CASE_3F:
  case CASE_40:
  case CASE_41:
  case CASE_42:
  case CASE_43:
  case CASE_44:
  case CASE_45:
  case CASE_46:
  case CASE_47:
  case CASE_48:
  case CASE_49:
  case CASE_4A:
  case CASE_4B:
  case CASE_4C:
  case CASE_4D:
  case CASE_4E:
  case CASE_51:
  case CASE_52:
  case CASE_78:
    break;
  case CASE_38:
  case CASE_39:
  case CASE_3A:
  case CASE_4F:
  case CASE_50:
  case CASE_53:
  case CASE_54:
  case CASE_55:
  case CASE_56:
  case CASE_57:
  case CASE_58:
  case CASE_59:
  case CASE_5A:
  case CASE_5B:
  case CASE_5C:
  case CASE_5D:
  case CASE_5E:
  case CASE_5F:
  case CASE_60:
  case CASE_61:
  case CASE_62:
  case CASE_63:
  case CASE_64:
  case CASE_65:
  case CASE_66:
  case CASE_67:
  case CASE_68:
  case CASE_69:
  case CASE_6A:
  case CASE_6B:
  case CASE_6C:
  case CASE_6D:
  case CASE_6E:
  case CASE_6F:
  case CASE_70:
  case CASE_71:
  case CASE_72:
  case CASE_73:
    return 0;
  }
  return 1;
}

// 004B7A60 FUN_004b7a60
#line 4 "decomp/ST.exe/functions/004B7A60/decomp.c"
void __fastcall st::fn_004B7A60(RecoveredRecord_004B7A60_1232A2D3 *param_1)

{
  param_1->field_04D0 = 0;
  param_1->field_04D4 = 0;
  return;
}

// 004B7A80 FUN_004b7a80
#line 4 "decomp/ST.exe/functions/004B7A80/decomp.c"
undefined4 __stdcall st::fn_004B7A80(void)

{
  return 0;
}

// 004B7AA0 FUN_004b7aa0
#line 4 "decomp/ST.exe/functions/004B7AA0/decomp.c"
undefined4 __fastcall st::fn_004B7AA0(TLOBaseTy *param_1)

{
  int iVar1;


  iVar1 = st::fn_004042AF(&param_1->field_01D5,'\x0e');
  if (iVar1 == param_1->field_01F5->field_020C) {
    if (param_1->field_04D0 == CASE_1) {
      param_1->field_04D0 = CASE_2;
      /* ST_CALLSITE[004B7AF1]: CALL 0x00402cf7; direct=00402CF7 TLOBaseTy::RotateSpr */
      st::fn_00402CF7(param_1,0);
    }
    else if (param_1->field_04D0 == CASE_3) {
      param_1->field_04D0 = CASE_0;
      /* ST_CALLSITE[004B7ADA]: CALL 0x00402cf7; direct=00402CF7 TLOBaseTy::RotateSpr */
      st::fn_00402CF7(param_1,0);
      return 0;
    }
  }
  return 0;
}

// 004B7B20 FUN_004b7b20
#line 4 "decomp/ST.exe/functions/004B7B20/decomp.c"
/* [STPrototypeApplier] Propagated parameter 3.
   Evidence: 004CAFC0 -> 004B7B20 @ 004CB1A3

   [STPrototypeApplier] Propagated parameter 4.
   Evidence: 004CAFC0 -> 004B7B20 @ 004CB1A3

   [STPrototypeRepairApplier] Propagated parameter 1.
   Evidence: 004CAFC0 -> 004B7B20 @ 004CB1A3 */

void __thiscall
st::fn_004B7B20(void *this,TLOBaseTy_sub_004CAFC0_param_1Enum param_1,int param_2,uint *param_3,
            uint *param_4)

{
  int iVar1;
  int iVar2;
  uint uVar4;
  int uVar3;
  int iVar5;

  /* ST_CALLSITE[004B7B35]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
  uVar3 = st::fn_004049B7(STField<char>(this,0x23d));
  uVar3 = (int)(byte)uVar3;
  iVar1 = STField<int>(this,0x245);
  iVar5 = uVar3 + -1;
  if (param_1 == CASE_C) {
    *param_3 = *(uint *)((&PTR_DAT_007b8310)[iVar1] +
                        (param_2 + (iVar5 + STField<int>(this,0x235) * 3) * 4) * 8);
    *param_4 = *(uint *)((&PTR_DAT_007b8310)[iVar1] +
                        (param_2 + (iVar5 + STField<int>(this,0x235) * 3) * 4) * 8 + 4);
  }
  else if ((0xc < (int)param_1) && ((int)param_1 < 0xf)) {
    iVar2 = STField<int>(this,0x4d0);
    if (iVar2 == 1) {
      *param_3 = *(uint *)((&PTR_DAT_007b5170)[iVar1] +
                          (param_2 + (iVar5 + STField<int>(this,0x235) * 3) * 4) * 8);
      *param_4 = *(uint *)((&PTR_DAT_007b5170)[iVar1] +
                          (param_2 + (iVar5 + STField<int>(this,0x235) * 3) * 4) * 8 + 4);
      return;
    }
    if (iVar2 != 2) {
      if (iVar2 != 3) {
        uVar4 = *(uint *)((&PTR_DAT_007b5170)[iVar1] +
                         (param_2 + (iVar5 + STField<int>(this,0x235) * 3) * 4) * 8);
        *param_4 = uVar4;
        *param_3 = uVar4;
        return;
      }
      *param_4 = *(uint *)((&PTR_DAT_007b5170)[iVar1] +
                          (param_2 + (iVar5 + STField<int>(this,0x235) * 3) * 4) * 8);
      *param_3 = *(uint *)((&PTR_DAT_007b5170)[iVar1] +
                          (param_2 + (iVar5 + STField<int>(this,0x235) * 3) * 4) * 8 + 4);
      return;
    }
    uVar4 = *(uint *)((&PTR_DAT_007b5170)[iVar1] +
                     (param_2 + (iVar5 + STField<int>(this,0x235) * 3) * 4) * 8 + 4);
    *param_4 = uVar4;
    *param_3 = uVar4;
    return;
  }
  return;
}

// 004B7D00 FUN_004b7d00
#line 4 "decomp/ST.exe/functions/004B7D00/decomp.c"
/* [STPrototypeRepairApplier] Propagated parameter 1.
   Evidence: 0047C050 -> 004B7D00 @ 0047C971
   [STAbiConsistencyApplier] full_eax_return target=return:-1: return=/int Evidence: all observed
   callers consume full EAX (3), none consume AL/AX, and every RET path defines full EAX; generic
   void/unsized transport requires at least two callers; sites=0047C050 @ 0047C1B2 -> read as EAX on
   every CFG path | 0047C050 @ 0047C403 -> read as EAX on every CFG path | 0047C050 @ 0047C971 ->
   killed on every CFG path | 005F07A0 @ 005F0892 -> read as EAX on every CFG path */

int __thiscall st::fn_004B7D00(void *this,STBoatC *param_1)

{
  int iVar1;

  iVar1 = 0;
  if (((STField<int>(this,0x245) == 0) && (STField<int>(this,0x4d0) == 0)) &&
     (STField<int>(this,0x4d4) == 0)) {
    iVar1 = 1;
    STField<int>(this,0x4d4) = param_1->field_0018;
  }
  return iVar1;
}

// 004B7D50 FUN_004b7d50
#line 4 "decomp/ST.exe/functions/004B7D50/decomp.c"
/* [STPrototypeRepairApplier] Propagated parameter 1.
   Evidence: 0047CF20 -> 004B7D50 @ 0047CFB6 */

bool __thiscall st::fn_004B7D50(void *this,STBoatC *param_1)

{
  bool bVar1;

  bVar1 = STField<int>(this,0x4d4) == param_1->field_0018;
  if (bVar1) {
    STField<undefined4>(this,0x4d4) = 0;
  }
  return bVar1;
}

// 004B7D90 FUN_004b7d90
#line 4 "decomp/ST.exe/functions/004B7D90/decomp.c"
/* [STAbiConsistencyApplier] full_eax_return: return=/int Evidence: all observed callers consume
   full EAX (1), none consume AL/AX, and every RET path defines full EAX; sites=005F07A0 @ 005F08AD
   -> TEST TEST EAX,EAX */

int __fastcall st::fn_004B7D90(int *param_1)

{
  int iVar1;

  iVar1 = param_1[0x134];
  if (iVar1 == 0) {
    param_1[0x134] = 1;
    /* ST_CALLSITE[004B7DAE]: CALL 0x00402cf7; direct=00402CF7 TLOBaseTy::RotateSpr */
    st::fn_00402CF7(reinterpret_cast<TLOBaseTy *>(param_1),0);
    /* ST_CALLSITE[004B7DBE]: CALL dword ptr [EAX + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/void;pointer:/void;/undefined4;/undefined4 */
    STStructuralVirtualCall<void>(param_1, 0x90, 3, 0x3cb);
  }
  return (uint)(iVar1 == 0);
}

// 004B7DE0 FUN_004b7de0
#line 4 "decomp/ST.exe/functions/004B7DE0/decomp.c"
bool __fastcall st::fn_004B7DE0(int *param_1)

{
  int iVar1;

  iVar1 = param_1[0x134];
  if (iVar1 == 2) {
    param_1[0x134] = 3;
    /* ST_CALLSITE[004B7DFC]: CALL 0x00402cf7; direct=00402CF7 TLOBaseTy::RotateSpr */
    st::fn_00402CF7(reinterpret_cast<TLOBaseTy *>(param_1),0);
    /* ST_CALLSITE[004B7E11]: CALL dword ptr [EAX + 0x90]; [STIndirectCallsiteApplier] exact slot 0x90; mode=structural-presentation; signature=__thiscall;/void;pointer:/void;/undefined4;/undefined4 */
    STStructuralVirtualCall<void>(param_1, 0x90, 3, 0x3cc);
  }
  return iVar1 == 2;
}

// 004B7E30 FUN_004b7e30
#line 4 "decomp/ST.exe/functions/004B7E30/decomp.c"
/* [STPrototypeApplier] Propagated parameter 1.
   Evidence: 0047D080 -> 004B7E30 @ 0047D79F; /STBoatC+0x6f7 */

undefined4 __thiscall
st::fn_004B7E30(void *this,STBoatC_field_06F7State param_1,int param_2,int param_3)

{
  int iVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  int iVar5;

  iVar3 = 0;
  iVar1 = 0;
  iVar4 = 0;
  iVar2 = iVar1;
  iVar5 = iVar4;
  if (param_1 == 0xfe) {
    iVar2 = param_3;
    if (((param_2 != 0xdd) && (iVar2 = iVar1, iVar5 = param_3, param_2 != 0xde)) &&
       (iVar5 = iVar4, param_2 == 0xe2)) {
      iVar3 = param_3;
    }
  }
  else if (param_1 == 0xfd) {
    iVar3 = 1000;
  }
  else if ((0 < (int)param_1) && ((int)param_1 < 0x29)) {
    iVar3 = *(int *)(&DAT_007e09dc + param_1 * 4);
    iVar2 = *(int *)(&DAT_007e055c + param_1 * 4);
    iVar5 = *(int *)(&DAT_007e079c + param_1 * 4);
  }
  st::fn_00403332(STField<int>(this,0x24),iVar2 * 3 + iVar3 + iVar5 * 2);
  return 0;
}

// 004B8C00 FUN_004b8c00
#line 4 "decomp/ST.exe/functions/004B8C00/decomp.c"
int __fastcall st::fn_004B8C00(RecoveredRecordView_004B8C00_A7F5FC12 *param_1)

{
  int iVar1;

  iVar1 = -1;
  if (param_1->field_0249 < 0) {
    switch(param_1->field_0245) {
    case 0:
    case 3:
    case 5:
      return 0;
    case 1:
      return 1;
    case 2:
    case 4:
      return 4;
    case 6:
      iVar1 = 6;
    }
    return iVar1;
  }
  return param_1->field_0249;
}

// 004B8C80 FUN_004b8c80
#line 4 "decomp/ST.exe/functions/004B8C80/decomp.c"
undefined4 __fastcall st::fn_004B8C80(TLOBaseTy *param_1)

{
  uint *puVar1;
  TLOBaseTy_field_0245State TVar2;
  AnonPointee_TLOBaseTy_01F5 *pAVar3;
  byte bVar4;
  int iVar5;
  int local_EAX_675;
  int local_EAX_852;
  int local_EAX_1028;
  int iVar5_mgD;
  int iVar6;
  int TVar6;
  int uVar4;
  TLOBaseTyVTable *pTVar7;
  uint uVar8;
  undefined2 arg_2;
  uint local_2c [2];
  int local_24;
  uint local_20;
  uint local_1c;
  uint local_18;
  RecoveredRecordView_0060D340_06E635D9 *local_c;
  int local_8;

  TVar2 = param_1->field_0245;
  local_8 = 0;
  if (TVar2 == CASE_1) {
    if (param_1->field_05DF == 5) {
      if (param_1->field_04CC + 2 <= g_playSystem_00802A38->field_00E4) {
        param_1->field_04CC = g_playSystem_00802A38->field_00E4;
        iVar5 = param_1->field_04C8;
        iVar6 = iVar5 + 1;
        param_1->field_04C8 = iVar6;
        if (PTR_00806724->entryCount + -1 <= iVar6) {
          local_18 = param_1->field_0008;
          local_24 = param_1->field_000C->systemId;
          local_20 = 0;
          local_1c = 10;

          st::fn_006E60A0(param_1,local_2c);
          return 0;
        }
        /* ST_CALLSITE[004B9478]: CALL 0x0040116d; direct=0040116D STT3DSprC::sub_004ACE30 */
        st::fn_0040116D
                  (reinterpret_cast<STT3DSprC *>(&param_1->field_01D5),PTR_00806724[1].entries[iVar5 + -0xc],
                   (int)PTR_00806724->field_002C);
        return 0;
      }
    }
    else {
      puVar1 = &param_1->field_01D5;

      iVar5 = st::fn_004042AF(puVar1,'\x04');
      if ((*(int *)&param_1->field_01F5->field_0xa4 <= iVar5) &&

         (iVar5 = st::fn_004042AF(puVar1,'\x05'),
         *(int *)&param_1->field_01F5->field_0xc8 <= iVar5)) {
        local_18 = param_1->field_0008;
        local_24 = param_1->field_000C->systemId;
        local_20 = 0;
        local_1c = 10;

        st::fn_006E60A0(param_1,local_2c);
        return 0;
      }
      /* ST_CALLSITE[004B9520]: CALL dword ptr [EAX + 0xd8] */
      param_1->vfunc_D8();

      iVar5 = st::fn_004042AF(puVar1,'\x04');
      if (iVar5 == *(int *)(&DAT_007cdf52 + *(int *)(&DAT_0079125c + param_1->field_0235 * 4) * 0x32
                           )) {
        /* ST_CALLSITE[004B9552]: CALL 0x00404264; direct=00404264 STT3DSprC::StopShow */
        st::fn_00404264(reinterpret_cast<STT3DSprC *>(puVar1),0xe);
        /* ST_CALLSITE[004B955B]: CALL 0x00404264; direct=00404264 STT3DSprC::StopShow */
        st::fn_00404264(reinterpret_cast<STT3DSprC *>(puVar1),0xd);
        /* ST_CALLSITE[004B9564]: CALL 0x00404264; direct=00404264 STT3DSprC::StopShow */
        st::fn_00404264(reinterpret_cast<STT3DSprC *>(puVar1),0xc);
        /* ST_CALLSITE[004B956D]: CALL 0x00404264; direct=00404264 STT3DSprC::StopShow */
        st::fn_00404264(reinterpret_cast<STT3DSprC *>(puVar1),9);
        /* ST_CALLSITE[004B9576]: CALL 0x00404264; direct=00404264 STT3DSprC::StopShow */
        st::fn_00404264(reinterpret_cast<STT3DSprC *>(puVar1),8);
        /* ST_CALLSITE[004B957F]: CALL 0x00404264; direct=00404264 STT3DSprC::StopShow */
        st::fn_00404264(reinterpret_cast<STT3DSprC *>(puVar1),7);
        /* ST_CALLSITE[004B9588]: CALL 0x00404264; direct=00404264 STT3DSprC::StopShow */
        st::fn_00404264(reinterpret_cast<STT3DSprC *>(puVar1),0x10);
        if (*(int *)(&DAT_00791a10 + param_1->field_0235 * 4) != 0) {
          /* ST_CALLSITE[004B95A0]: CALL 0x00403616; direct=00403616 TLOBaseTy::sub_004CBF70 */
          st::fn_00403616(param_1);
        }
        uVar8 = (uint)(param_1->field_024D == 4);
        /* ST_CALLSITE[004B95BD]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
        uVar4 = st::fn_004049B7(*(char *)&param_1->field_0024);
        uVar4 = (int)(byte)uVar4;
        st::fn_00404A7F((int)param_1->field_0041,(int)param_1->field_0043,
                           (int)param_1->field_0045,param_1->field_05AC,reinterpret_cast<int *>(param_1),0xffffffff,
                           0xffffffff,uVar4,uVar8);
        return 0;
      }
      iVar5 = *(int *)(&DAT_0079125c + param_1->field_0235 * 4);

      iVar6 = st::fn_004042AF(puVar1,'\x04');
      if (iVar6 == *(int *)(&DAT_007cdf5a + iVar5 * 0x32)) {
        /* ST_CALLSITE[004B962C]: CALL 0x00404183; direct=00404183 STT3DSprC::LoadSequence */
        iVar5 = st::fn_00404183
                          (reinterpret_cast<STT3DSprC *>(puVar1),5,PTR_00806764,st::mutable_c_string("expl_bbt0" + iVar5 * 0x32),
                           CASE_1D);
        if (iVar5 != 0) {
          return 0xffff;
        }
        /* ST_CALLSITE[004B9652]: CALL 0x00405240; direct=00405240 STT3DSprC::StartShow */
        st::fn_00405240(reinterpret_cast<STT3DSprC *>(puVar1),5,g_playSystem_00802A38->field_00E4);
      }
    }
    return 0;
  }
  if (TVar2 == CASE_5) {
    if (((param_1->field_0299 != 0) &&

        (iVar5 = st::fn_004042AF(&param_1->field_01D5,'\x0e'),
        param_1->field_01F5->field_0208 + *(int *)&param_1->field_0x2a1 <= iVar5)) &&
       (*(int *)&param_1->field_0x29d == 0)) {
      /* ST_CALLSITE[004B917B]: CALL 0x00403efe; direct=00403EFE TLOBaseTy::sub_004C4550 */
      st::fn_00403EFE(param_1,nullptr);
    }
  }
  else if (TVar2 == CASE_6) {
    if (param_1->field_04BC != 4) {
      /* ST_CALLSITE[004B8FBE]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
      bVar4 = st::fn_004049B7((char)param_1->field_023D);
      if (bVar4 == 3) {
        /* ST_CALLSITE[004B8FD4]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
        local_EAX_852 = st::fn_004049B7((char)param_1->field_023D);
        if (g_playSystem_00802A38->field_00E4 <
            *(int *)(&DAT_007e3dc0 + ((uint)(byte)local_EAX_852 + param_1->field_0235 * 3) * 4) / 3
            + param_1->field_04B8) goto cf_common_exit_004B9130;
      }
      else {

        iVar5 = st::fn_004042AF(&param_1->field_01D5,'\x05');
        if (iVar5 != *(int *)&param_1->field_01F5->field_0xc8) goto cf_common_exit_004B9130;
        iVar5 = param_1->field_04BC;
        if (iVar5 == 1) {
          param_1->field_04BC = 2;
          /* ST_CALLSITE[004B9056]: CALL 0x004022a7; direct=004022A7 TLOBaseTy::LoadImages */
          st::fn_004022A7(param_1);
          /* ST_CALLSITE[004B905F]: CALL dword ptr [EAX + 0xd8] */
          param_1->vfunc_D8();
          return 0;
        }
        if (iVar5 == 2) {
          /* ST_CALLSITE[004B9084]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
          local_EAX_1028 = st::fn_004049B7((char)param_1->field_023D);
          if (*(int *)(&DAT_007e3dc0 + ((uint)(byte)local_EAX_1028 + param_1->field_0235 * 3) * 4) /
              3 + param_1->field_04B8 <= g_playSystem_00802A38->field_00E4) {
            /* ST_CALLSITE[004B90D2]: CALL dword ptr [EDX + 0x90] */
            param_1->vfunc_90(3,0x361);
            param_1->field_04BC = 3;
            /* ST_CALLSITE[004B90E4]: CALL 0x004022a7; direct=004022A7 TLOBaseTy::LoadImages */
            st::fn_004022A7(param_1);
            /* ST_CALLSITE[004B90F4]: CALL dword ptr [EAX + 0x90] */
            param_1->vfunc_90(3,0x361);
            /* ST_CALLSITE[004B90FE]: CALL dword ptr [EAX + 0xd8] */
            param_1->vfunc_D8();
            return 0;
          }
          goto cf_common_exit_004B9130;
        }
        if (iVar5 != 3) goto cf_common_exit_004B9130;
      }
      param_1->field_04BC = 4;
      /* ST_CALLSITE[004B911A]: CALL 0x004022a7; direct=004022A7 TLOBaseTy::LoadImages */
      st::fn_004022A7(param_1);
      /* ST_CALLSITE[004B912A]: CALL dword ptr [EDX + 0x90] */
      param_1->vfunc_90(3,0x362);
cf_common_exit_004B9130:
      /* ST_CALLSITE[004B9134]: CALL dword ptr [EAX + 0xd8] */
      param_1->vfunc_D8();
      return 0;
    }
    puVar1 = &param_1->field_01D5;

    iVar5 = st::fn_004042AF(puVar1,'\x04');
    if (iVar5 == 0x15) {
      /* ST_CALLSITE[004B8CD8]: CALL 0x00404264; direct=00404264 STT3DSprC::StopShow */
      st::fn_00404264(reinterpret_cast<STT3DSprC *>(puVar1),0xe);
      /* ST_CALLSITE[004B8CE1]: CALL 0x00404264; direct=00404264 STT3DSprC::StopShow */
      st::fn_00404264(reinterpret_cast<STT3DSprC *>(puVar1),0xd);
      /* ST_CALLSITE[004B8CEA]: CALL 0x00404264; direct=00404264 STT3DSprC::StopShow */
      st::fn_00404264(reinterpret_cast<STT3DSprC *>(puVar1),0xc);
      /* ST_CALLSITE[004B8CF3]: CALL 0x00404264; direct=00404264 STT3DSprC::StopShow */
      st::fn_00404264(reinterpret_cast<STT3DSprC *>(puVar1),9);
      /* ST_CALLSITE[004B8CFC]: CALL 0x00404264; direct=00404264 STT3DSprC::StopShow */
      st::fn_00404264(reinterpret_cast<STT3DSprC *>(puVar1),8);
      /* ST_CALLSITE[004B8D05]: CALL 0x00404264; direct=00404264 STT3DSprC::StopShow */
      st::fn_00404264(reinterpret_cast<STT3DSprC *>(puVar1),7);
      /* ST_CALLSITE[004B8D0E]: CALL 0x00404264; direct=00404264 STT3DSprC::StopShow */
      st::fn_00404264(reinterpret_cast<STT3DSprC *>(puVar1),0x10);
      if (*(int *)(&DAT_00791a10 + param_1->field_0235 * 4) != 0) {
        /* ST_CALLSITE[004B8D26]: CALL 0x00403616; direct=00403616 TLOBaseTy::sub_004CBF70 */
        st::fn_00403616(param_1);
      }
      /* ST_CALLSITE[004B8D2D]: CALL 0x00405768; direct=00405768 TLOBaseTy::sub_004CC900 */
      st::fn_00405768(param_1);
      /* ST_CALLSITE[004B8D36]: CALL 0x00404264; direct=00404264 STT3DSprC::StopShow */
      st::fn_00404264(reinterpret_cast<STT3DSprC *>(puVar1),5);
      /* ST_CALLSITE[004B8D3F]: CALL dword ptr [EDX + 0x8] */
      iVar5 = param_1->vfunc_08();
      if (iVar5 != 0) {
        /* ST_CALLSITE[004B8D50]: CALL dword ptr [EAX + 0xe8] */
        param_1->SetActivity(0);
        /* ST_CALLSITE[004B8D5A]: CALL dword ptr [EAX + 0xd8] */
        param_1->vfunc_D8();
        return 0;
      }
      goto cf_common_exit_004B9130;
    }

    iVar5 = st::fn_004042AF(puVar1,'\x04');
    if (iVar5 != *(int *)&param_1->field_01F5->field_0xa4) goto cf_common_exit_004B9130;
    if (*(int *)(&DAT_007e1c50 + (param_1->field_0235 * 3 + param_1->field_0239) * 4) != 0) {

      st::fn_00404412(*(char *)&param_1->field_0024,
                         (param_1->field_05D7 *
                          *(int *)(&DAT_007e1c50 +
                                  (param_1->field_0235 * 3 + param_1->field_0239) * 4) * 0x3c) /
                         10000);
    }
    if (*(int *)(&DAT_007e24fc + (param_1->field_0235 * 3 + param_1->field_0239) * 4) != 0) {

      st::fn_004055E7(*(char *)&param_1->field_0024,
                         (param_1->field_05D7 *
                          *(int *)(&DAT_007e24fc +
                                  (param_1->field_0235 * 3 + param_1->field_0239) * 4) * 0x3c) /
                         10000);
    }
    if (*(int *)(&DAT_008545ac + (param_1->field_0235 * 3 + param_1->field_0239) * 4) != 0) {

      st::fn_00404336(*(char *)&param_1->field_0024,
                         (param_1->field_05D7 *
                          *(int *)(&DAT_008545ac +
                                  (param_1->field_0235 * 3 + param_1->field_0239) * 4) * 0x3c) /
                         10000);
    }
    if (*(int *)(&DAT_007e3160 + (param_1->field_0235 * 3 + param_1->field_0239) * 4) != 0) {

      st::fn_00405E6B((int)param_1->field_0024,
                         (param_1->field_05D7 *
                          *(int *)(&DAT_007e3160 +
                                  (param_1->field_0235 * 3 + param_1->field_0239) * 4) * 0x3c) /
                         10000);
    }

    st::fn_004028F6(*(char *)&param_1->field_0024);
    if (param_1->field_0024 == (byte *)(uint)(byte)param_1->field_0010->field_112D) {
      /* ST_CALLSITE[004B8EEB]: CALL 0x00404b8d; direct=00404B8D STAllPlayersC::sub_004D8B70 */
      st::fn_00404B8D(g_allPlayers_007FA174,(char)param_1->field_0024);
    }
    if (param_1->field_0024 != (byte *)(uint)(byte)param_1->field_0010->field_112D)
    goto cf_common_exit_004B8F5A;
    st::fn_00402D5B(0,(float)param_1->field_01F9,(float)param_1->field_01FD);
    /* ST_CALLSITE[004B8F23]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
    local_EAX_675 = st::fn_004049B7(*(char *)&param_1->field_0024);
    local_EAX_675 = (int)(byte)local_EAX_675;
    if (local_EAX_675 == 1) {
      pTVar7 = param_1->vtable;
      arg_2 = 0x68;
    }
    else {
      if (local_EAX_675 == 2) {
        /* ST_CALLSITE[004B8F44]: CALL dword ptr [EAX + 0x90] */
        param_1->vfunc_90(6,0x69);
        goto cf_common_exit_004B8F5A;
      }
      if (local_EAX_675 != 3) goto cf_common_exit_004B8F5A;
      pTVar7 = param_1->vtable;
      arg_2 = 0x6a;
    }
    /* ST_CALLSITE[004B8F54]: CALL dword ptr [EDX + 0x90] */
    (*pTVar7->vfunc_90)(param_1,6,arg_2);
cf_common_exit_004B8F5A:
    param_1->field_0241 = 0;
    param_1->field_05D7 = 0;
    param_1->field_05DF = 1;
    /* ST_CALLSITE[004B8F75]: CALL 0x004010aa; direct=004010AA TLOBaseTy::SetState */
    st::fn_004010AA(param_1,1,0);
    local_18 = param_1->field_0008;
    local_24 = param_1->field_000C->systemId;
    local_20 = 0;
    local_1c = 10;

    st::fn_006E60A0(param_1,local_2c);
    /* ST_CALLSITE[004B8FA2]: CALL dword ptr [EAX + 0xd8] */
    param_1->vfunc_D8();
    return 0;
  }
  if (((param_1->field_0255 == 0) || (param_1->field_0245 != CASE_0)) || (param_1->field_0249 != 2))
  {
    if (param_1->field_0245 != CASE_4) {

      iVar5 = st::fn_004042AF(&param_1->field_01D5,'\x0e');
      if (((iVar5 == param_1->field_01F5->field_020C) &&
          (local_8 = 1, param_1->field_05AC == CASE_65)) &&
         ((param_1->field_0408 != 0 &&
          ((param_1->field_040C != nullptr &&

           (iVar5_mgD = st::fn_006E62D0
                                  (g_playSystem_00802A38,param_1->field_040C,reinterpret_cast<int *>(&local_c)),
           iVar5_mgD == 0)))))) {

        st::fn_004016EA(local_c);
        /* ST_CALLSITE[004B92CD]: CALL dword ptr [EAX + 0x90] */
        param_1->vfunc_90(3,0x3d9);
      }
      if (*(int *)(&DAT_00791a10 + param_1->field_0235 * 4) != 0) {

        local_8 = st::fn_00405E75(reinterpret_cast<RecoveredRecordView_004CC130_E53952B7 *>(param_1));
      }
      goto cf_common_join_004B92EE;
    }
    if (param_1->field_03DC != 0) goto cf_common_join_004B92EE;
  }
  else {
    if (g_playSystem_00802A38->field_00E4 <
        *(int *)(&DAT_00792040 + param_1->field_0235 * 4) + param_1->field_0285)
    goto cf_common_join_004B92EE;
    param_1->field_0285 = g_playSystem_00802A38->field_00E4;
    iVar5 = param_1->field_0259 / 0xf;
    if (*(int *)(&DAT_007be8c8 + iVar5 * 0x60) != 0) {
      iVar5 = (((*(int *)(&DAT_007be8c8 + iVar5 * 0x60) < 1) - 1 & 2) - 1) + iVar5;
      if (iVar5 < 0x18) {
        if (iVar5 < 0) {
          iVar5 = 0x17;
        }
        /* ST_CALLSITE[004B9241]: CALL 0x00403ad0; direct=00403AD0 TLOBaseTy::sub_004B98E0 */
        st::fn_00403AD0(param_1,iVar5 * 0xf);
      }
      else {
        /* ST_CALLSITE[004B9225]: CALL 0x00403ad0; direct=00403AD0 TLOBaseTy::sub_004B98E0 */
        st::fn_00403AD0(param_1,0);
      }
      goto cf_common_join_004B92EE;
    }
  }
  local_8 = 1;
cf_common_join_004B92EE:
  puVar1 = &param_1->field_01D5;
  /* ST_CALLSITE[004B92F8]: CALL 0x004022ac; direct=004022AC STT3DSprC::sub_004ACD30 */
  iVar5 = st::fn_004022AC(reinterpret_cast<STT3DSprC *>(puVar1),'\x0e');
  /* ST_CALLSITE[004B9303]: CALL 0x004022ac; direct=004022AC STT3DSprC::sub_004ACD30 */
  iVar6 = st::fn_004022AC(reinterpret_cast<STT3DSprC *>(puVar1),'\r');
  /* ST_CALLSITE[004B9310]: CALL 0x004022ac; direct=004022AC STT3DSprC::sub_004ACD30 */
  if (((iVar6 < iVar5) && (iVar5 = st::fn_004022AC(reinterpret_cast<STT3DSprC *>(puVar1),'\r'), 1 < iVar5)) &&

     (iVar5 = st::fn_0040448F(), iVar5 == 2)) {
    pAVar3 = param_1->field_01F5;
    iVar5 = pAVar3->field_0208;
    if (iVar5 < (int)pAVar3->field_020C) {
      iVar5 = pAVar3->field_0210 - iVar5;
    }
    else {
      iVar5 = iVar5 - pAVar3->field_0210;
    }
    local_c = /* ST_CALLSITE[004B9354]: CALL 0x004022ac; direct=004022AC STT3DSprC::sub_004ACD30 */
    STPointerBoundaryCast<RecoveredRecordView_0060D340_06E635D9 *>(st::fn_004022AC(reinterpret_cast<STT3DSprC *>(puVar1),'\x0e'));
    /* ST_CALLSITE[004B9362]: CALL 0x004022ac; direct=004022AC STT3DSprC::sub_004ACD30 */
    iVar6 = st::fn_004022AC(reinterpret_cast<STT3DSprC *>(puVar1),'\r');
    if (((int)local_c + (-1 - iVar6) <= iVar5) && ((param_1->field_01F1 & 0x2000U) == 0)) {
      /* ST_CALLSITE[004B9382]: CALL 0x0040384b; direct=0040384B TLOBaseTy::sub_004CA7B0 */
      st::fn_0040384B(param_1,0xd,0);
    }
  }
  if ((local_8 != 0) &&
     /* ST_CALLSITE[004B9390]: CALL 0x00404f20; direct=00404F20 thunk_FUN_004b8c00; [STCallResultViewApplier] presentation_only; exact direct-call result=pointer:/TLOBaseTy; source view only; no Ghidra override */
     (TVar6 = st::fn_00404F20(reinterpret_cast<RecoveredRecordView_004B8C00_A7F5FC12 *>(param_1)),
     TVar6 != param_1->field_0245)) {
    /* ST_CALLSITE[004B93A2]: CALL 0x004010aa; direct=004010AA TLOBaseTy::SetState */
    st::fn_004010AA(param_1,TVar6,1);
  }
  if ((param_1->field_05DF != 0) && (param_1->field_04CC + 2 <= g_playSystem_00802A38->field_00E4))
  {
    param_1->field_04CC = g_playSystem_00802A38->field_00E4;
    iVar5 = param_1->field_04C8;
    iVar6 = iVar5 + -1;
    param_1->field_04C8 = iVar6;
    if (iVar6 == 0) {
      iVar6 = 0;
      param_1->field_05DF = 0;
      uVar8 = 0;
    }
    else {
      iVar6 = (int)PTR_00806724->field_002C;
      uVar8 = PTR_00806724->entries[iVar5 + -1];
    }
    /* ST_CALLSITE[004B9405]: CALL 0x0040116d; direct=0040116D STT3DSprC::sub_004ACE30 */
    st::fn_0040116D(reinterpret_cast<STT3DSprC *>(&param_1->field_01D5),uVar8,iVar6);
  }
  /* ST_CALLSITE[004B940E]: CALL dword ptr [EDX + 0xd8] */
  param_1->vfunc_D8();
  return 0;
}

// 004B9920 FUN_004b9920
#line 4 "decomp/ST.exe/functions/004B9920/decomp.c"
undefined4 __fastcall st::fn_004B9920(RecoveredRecordView_004B9920_DBB1F4AD *param_1)

{
  int iVar1;

  iVar1 = param_1->field_05AC;
  if ((iVar1 == 0x34) || (iVar1 == 0x5b)) {

    st::fn_004037B0(reinterpret_cast<RecoveredRecord_004DE030_FF2F073D *>(param_1));
  }
  else if (iVar1 == 0x48) {

    st::fn_00402167(reinterpret_cast<RecoveredRecord_004DF950_B7AEE0F8 *>(param_1));
  }
  else if (iVar1 == 100) {

    st::fn_00405AAB(reinterpret_cast<RecoveredRecord_004E4480_A040BC9C *>(param_1));
  }
  else if (iVar1 == 0x62) {

    st::fn_00401D52(reinterpret_cast<RecoveredRecord_004E28D0_27E8535E *>(param_1));
  }
  else if (iVar1 == 0x6e) {

    st::fn_00404FB6(reinterpret_cast<RecoveredRecord_004DD2B0_72D0AD44 *>(param_1));
  }
  else if (iVar1 == 0x4d) {

    st::fn_004045A2(reinterpret_cast<RecoveredRecord_004DEF50_827A6EEF *>(param_1));
  }
  else if (iVar1 == 0x43) {

    st::fn_004031CF(reinterpret_cast<RecoveredRecord_004DF100_3B3D6BBD *>(param_1));
  }
  else if (iVar1 == 0x73) {

    st::fn_004034C7(reinterpret_cast<RecoveredRecord_004ECAC0_58E78526 *>(param_1));
  }
  else if (iVar1 == 0x3a) {

    st::fn_00401645();
  }
  else if (iVar1 == 0x65) {

    st::fn_004037C4(reinterpret_cast<RecoveredRecord_004E48F0_57009E81 *>(param_1));
  }
  else if ((iVar1 == 0x3b) || (iVar1 == 0x60)) {

    st::fn_004012EE(reinterpret_cast<RecoveredRecord_004DFE90_BF94B3BE *>(param_1));
  }
  if (param_1->field_05AC == 0x5c) {
    g_packedRecords_A62x8[param_1->field_0024].field1965_0x9ca = 1;
  }
  return 0;
}

// 004B9BB0 FUN_004b9bb0
#line 4 "decomp/ST.exe/functions/004B9BB0/decomp.c"
/* [STPrototypeApplier] Propagated parameter 2.
   Evidence: raw retained-width parameter lifetime: width=2, reads=1, sites=004B9C6C MOV AX,word ptr
   [EBP + 0xc] */

undefined4 __thiscall st::fn_004B9BB0(void *this,int param_1,ushort param_2,word param_3)

{
  byte bVar1;
  int iVar2;
  STMessage local_24;

  iVar2 = STField<int>(this,0x241) - param_1;
  STField<int>(this,0x241) = iVar2;
  /* ST_CALLSITE[004B9BDA]: CALL 0x004049b7; direct=004049B7 LookupRecordByte */
  bVar1 = st::fn_004049B7(STField<char>(this,0x23d));
  STField<int>(this,0x5d7) =
       (iVar2 * 100) / *(int *)(&DAT_007e4178 + ((uint)bVar1 + STField<int>(this,0x235) * 3) * 4);
  if (iVar2 < 1) {
    iVar2 = STField<int>(this,0x245);
    STField<undefined4>(this,0x241) = 0;
    STField<undefined4>(this,0x5d7) = 0;
    if (((iVar2 == 0) || (iVar2 == 4)) || (iVar2 == 5)) {
      STField<undefined4>(this,0x5df) = 0;
      /* ST_CALLSITE[004B9C49]: CALL 0x004010aa; direct=004010AA TLOBaseTy::SetState */
      st::fn_004010AA(static_cast<TLOBaseTy *>(this),1,1);
      if (g_aiBossClass_008117BC != nullptr) {
        local_24.arg0.words.high = STField<word>(this,0x32);
        local_24.arg0.words.low = STField<word>(this,0x24);
        local_24.arg1.words.high = param_3;
        local_24.id = 0x5dd1;
        local_24.arg1.words.low = param_2;
        /* ST_CALLSITE[004B9C85]: CALL dword ptr [EAX]; [STIndirectCallsiteApplier] exact slot 0x0; mode=dispatch; signature=__thiscall;/int;pointer:/AiBossClassTy;pointer:/SubmarineTitans/Recovered/STMessage */
        g_aiBossClass_008117BC->GetMessage(&local_24);
        return 0;
      }
    }
  }
  else {
    st::fn_00403BCF(static_cast<int *>(this));
  }
  return 0;
}

// 004B9CF0 FUN_004b9cf0
#line 4 "decomp/ST.exe/functions/004B9CF0/decomp.c"
/* [STPrototypeApplier] Propagated parameter 0.
   Evidence: 0047DF00 -> 004B9CF0 @ 0047E45E | 0047DF00 -> 004B9CF0 @ 0047EAF1

   [STPrototypeApplier] Propagated return.
   Evidence: 004B9CF0 returns zeroed full register at 004B9D04 @ 004B9D07 */

uint __fastcall st::fn_004B9CF0(RecoveredRecordView_004B9D90_09AED060 *param_1)

{

  st::fn_0040142E(reinterpret_cast<TLOBaseTy *>(param_1));
  *(undefined4 *)&param_1->field_0x4b4 = 1;
  return 0;
}

// 004B9D20 FUN_004b9d20
#line 4 "decomp/ST.exe/functions/004B9D20/decomp.c"
/* [STPrototypeApplier] Propagated parameter 1.
   Evidence: 0047FAD0 -> 004B9D20 @ 0047FCC0; STBoatC::BackDismant this; stable alias ESI */

undefined4 __thiscall st::fn_004B9D20(void *this,STBoatC *param_1)

{
  if (((STField<int>(this,0x4b4) != 0) && (STField<int>(this,0x4b0) == param_1->field_0018))
     && (STField<int>(this,0x245) != 6)) {
    STField<undefined4>(this,0x4b4) = 0;
    return 1;
  }
  return 0;
}

// 004B9D90 FUN_004b9d90
#line 4 "decomp/ST.exe/functions/004B9D90/decomp.c"
/* [STReturnSemanticsApplier] machine_word_predicate.
   Evidence: every reachable RET is immediately dominated by an exact full-EAX definition of 0 or 1,
   and at least two resolved callers consume the machine word; machine CFG audit: used=15,
   ignored=0, unknown=0 */

int __fastcall st::fn_004B9D90(RecoveredRecordView_004B9D90_09AED060 *param_1)

{
  int iVar1;
  int iVar3;
  int iVar2;
  bool bVar4;

  iVar1 = param_1->field_0245;
  if (iVar1 == 1) {
    return 0;
  }
  if (iVar1 == 6) {
    return 0;
  }
  if (iVar1 == 4) {
    return 0;
  }
  iVar1 = param_1->field_05AC;
  switch(iVar1) {
  case 0x32:
  case 0x40:
  case 0x49:
  case 0x5c:
    iVar3 = param_1->field_04D0;
    if (iVar3 != 0) {
      if ((iVar3 != 1) && (iVar3 != 2)) {
        return 0;
      }
      if (iVar1 == 0x40) {
        return 0;
      }
      if (iVar1 == 0x49) {
        return 0;
      }
    }
    break;
  case 0x33:
    if (param_1->field_04D0 != 0) {
      return 0;
    }
    if (param_1->field_04F8 != 0) {
      return 0;
    }
    break;
  case 0x37:
  case 0x6c:
    if (param_1->field_04D8 != 0xffff) {
      return 0;
    }
    if (iVar1 == 0x6c) {

      iVar2 = st::fn_00404160(reinterpret_cast<RecoveredRecord_004E9930_E29CCD11 *>(param_1));
      if (iVar2 == 0) {
        return 0;
      }
      iVar1 = param_1->field_061B;
      if (iVar1 == 0) {
        return 0;
      }
      if (STField<int>(iVar1,0x20) != 1000) {
        return 0;
      }
      if (STField<int>(iVar1,0x4D8) != 0xffff) {
        return 0;
      }
      if (g_worldGrid.sizeZ + -1 <= STField<int>(iVar1,0x5B8)) {
        return 0;
      }
    }
    break;
  case 0x38:
  case 0x39:
  case 0x3b:
  case 0x4f:
  case 0x52:
  case 0x5e:
  case 0x5f:
  case 0x60:
    if (param_1->field_04D0 != 0) {
      return 0;
    }
    if (param_1->field_04D8 != -1) {
      return 0;
    }
    break;
  case 0x45:
    bVar4 = param_1->field_04D0 == 3;
    goto LAB_004b9e45;
  case 0x4e:
  case 0x70:
  case 0x72:
    bVar4 = param_1->field_04D0 == 4;
LAB_004b9e45:
    if (bVar4) {
      return 0;
    }
    break;
  case 99:
    if ((param_1->field_04D0 == 0) && (param_1->field_04D4 == 0)) {
      return 0;
    }
  }
  return 1;
}

// 004BE1A0 FUN_004be1a0
#line 4 "decomp/ST.exe/functions/004BE1A0/decomp.c"
undefined4 __fastcall st::fn_004BE1A0(int *param_1)

{
  int iVar1;

  if ((STField<byte>(param_1,0x1d1) & 2) == 0) {
    /* ST_CALLSITE[004BE1AB]: CALL dword ptr [EAX + 0xf8]; [STIndirectCallsiteApplier] exact slot 0xF8; mode=structural-presentation; signature=__thiscall;/undefined4;pointer:/void */
    iVar1 = STStructuralVirtualCall<undefined4>(param_1, 0xF8);
    if (iVar1 != 0) {
      return 1;
    }
  }
  return 0;
}

// 004BE200 FUN_004be200
#line 1 "decomp/ST.exe/functions/004BE200/decomp.c"

void __stdcall st::fn_004BE200(void)

{
  st::fn_00403C9C();
  return;
}

// 004BE350 CreateTLOBase
#line 4 "decomp/ST.exe/functions/004BE350/decomp.c"
/* [STUnclaimedCodeApplier] Exact function entry recovered from thunk_target.
   Evidence: P:007CA7DC>00403B84

   [STObjectFactoryApplier] Central object factory for 0x01FF (ST_OBJECT_TYPE_01FF).
   Evidence: registry[23] at 007CA7D8 stores type 0x01FF and executable pointer 00403B84; allocation
   size 1571 has no unique current class-layout match */

TLOBaseTy * __cdecl st::fn_004BE350(void)

{
  TLOBaseTy *pTVar1;

  /* ST_CALLSITE[004BE355]: CALL 0x006b04d0; direct=006B04D0 FUN_006b04d0; [STCallResultViewApplier] readability_validated; exact direct-call result=pointer:/TLOBaseTy; signature=__stdcall;pointer:/TLOBaseTy;/uint */
  pTVar1 = st::pointer_boundary_cast<TLOBaseTy *>(st::fn_006B04D0(0x623));
  if (pTVar1 != nullptr) {
    pTVar1 = st::fn_004030AD(pTVar1);
    return pTVar1;
  }
  return nullptr;
}
