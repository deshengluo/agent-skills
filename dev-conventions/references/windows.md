# Windows 11

默认使用 Windows PowerShell 5.1。在 PowerShell 中可用 `$PSVersionTable.PSVersion` 确认版本。5.1 不支持 `&&`、`||` 和三元运算符，前一步成功后再执行下一步可用 `A; if ($?) { B }`。使用其他终端时按实际语法执行。Node 通常由 nvm-windows 管理。
