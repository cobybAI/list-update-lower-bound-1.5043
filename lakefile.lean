import Lake
open Lake DSL
package luaudit
lean_lib LUAudit where
  precompileModules := true
lean_lib Certificates where
  precompileModules := true
lean_lib Theorems
@[default_target] lean_exe luaudit where
  root := `Main
