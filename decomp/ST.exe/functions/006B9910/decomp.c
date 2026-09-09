#include "../../pseudocode_runtime.h"


/* [STPrototypeApplier] Propagated parameter 1.
   Evidence: 006736F0 -> 006B9910 @ 00673830 | 006B7190 -> 006B9910 @ 006B723F

   [STReturnSemanticsApplier] repair_false_machine_eax_return.
   Evidence: the earlier machine return was admitted only because a self-zeroing XOR/SUB was
   misclassified as reading the call result; every resolved caller now proves an exact EAX kill;
   machine CFG audit: used=0, ignored=21, unknown=0 */

void FUN_006b9910(void *param_1,int param_2)

{
  int *piVar1;
  int *piVar2;

  *(undefined4 *)param_2 = 0;
  piVar1 = *(int **)param_1;
  if (piVar1 != nullptr) {
    for (piVar2 = (int *)*piVar1; piVar2 != nullptr; piVar2 = (int *)*piVar2) {
      piVar1 = piVar2;
    }
    *piVar1 = param_2;
    return;
  }
  *(int *)param_1 = param_2;
  return;
}

