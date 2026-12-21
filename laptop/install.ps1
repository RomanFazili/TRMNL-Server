# Runs battery.py in the background whenever you are logged in to Windows.
# Windows checks every 5 minutes, so it also comes back after a restart or a crash.
$action = New-ScheduledTaskAction -WorkingDirectory $PSScriptRoot `
    -Execute "$PSScriptRoot\.venv\Scripts\pythonw.exe" -Argument "battery.py"
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) `
    -RepetitionInterval (New-TimeSpan -Minutes 5)
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -StartWhenAvailable `
    -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit ([TimeSpan]::Zero)
Register-ScheduledTask -TaskName "TRMNL battery" -Force `
    -Action $action -Trigger $trigger -Settings $settings
