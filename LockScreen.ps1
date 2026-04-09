Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

$animals = @(
    @{Name="Fish"},
    @{Name="Dolphin"},
    @{Name="Whale"},
    @{Name="Turtle"},
    @{Name="Octopus"},
    @{Name="Jellyfish"},
    @{Name="Crab"},
    @{Name="Lobster"},
    @{Name="Starfish"},
    @{Name="Seahorse"},
    @{Name="Coral"},
    @{Name="Shell"}
)

$global:clickSequence = @()
$global:locked = $false
$global:lockSequence = @()
$global:showingMessageBox = $false
$global:buttons = @()
$global:positions = @()

$form = New-Object System.Windows.Forms.Form
$form.Text = "Ocean Aquarium Lock Screen"
$form.Size = New-Object System.Drawing.Size(1000, 700)
$form.StartPosition = "CenterScreen"
$form.FormBorderStyle = "Sizable"
$form.MaximizeBox = $true
$form.MinimizeBox = $false
$form.TopMost = $true
$form.KeyPreview = $true
$form.BackColor = [System.Drawing.Color]::FromArgb(240, 248, 255)

$statusLabel = New-Object System.Windows.Forms.Label
$statusLabel.Text = "Status: Unlocked"
$statusLabel.Font = New-Object System.Drawing.Font("Arial", 14)
$statusLabel.Size = New-Object System.Drawing.Size(200, 30)
$statusLabel.TextAlign = [System.Drawing.ContentAlignment]::MiddleCenter
$form.Controls.Add($statusLabel)

function Update-ButtonLayout {
    $formWidth = $form.ClientSize.Width
    $formHeight = $form.ClientSize.Height
    
    $margin = 40
    $columns = 4
    $rows = 3
    
    $availableWidth = $formWidth - ($margin * 2)
    $availableHeight = $formHeight - 100 - ($margin * 2)
    
    $buttonWidth = [math]::Floor(($availableWidth - ($columns - 1) * 20) / $columns)
    $buttonHeight = [math]::Floor(($availableHeight - ($rows - 1) * 20) / $rows)
    
    if ($buttonWidth -lt 100) {
        $buttonWidth = 100
    }
    if ($buttonHeight -lt 100) {
        $buttonHeight = 100
    }
    
    $positions = @()
    $totalButtonWidth = $columns * $buttonWidth + ($columns - 1) * 20
    $totalButtonHeight = $rows * $buttonHeight + ($rows - 1) * 20
    $startX = ($formWidth - $totalButtonWidth) / 2
    $startY = ($formHeight - 100 - $totalButtonHeight) / 2
    
    $row = 0
    $col = 0
    for ($i = 0; $i -lt $global:buttons.Length; $i++) {
        $x = $startX + $col * ($buttonWidth + 20)
        $y = $startY + $row * ($buttonHeight + 20)
        $positions += @{X = $x; Y = $y; Width = $buttonWidth; Height = $buttonHeight}
        
        $col++
        if ($col -ge $columns) {
            $col = 0
            $row++
        }
    }
    
    $global:positions = $positions
    
    for ($i = 0; $i -lt $global:buttons.Length; $i++) {
        $btn = $global:buttons[$i]
        $pos = $positions[$i]
        $btn.Size = New-Object System.Drawing.Size($pos.Width, $pos.Height)
        $btn.Location = New-Object System.Drawing.Point($pos.X, $pos.Y)
    }
    
    $lockX = $margin
    $lockY = $formHeight - 60
    $lockBtn.Location = New-Object System.Drawing.Point($lockX, $lockY)
    
    $unlockX = $margin
    $unlockY = $formHeight - 60
    $unlockBtn.Location = New-Object System.Drawing.Point($unlockX, $unlockY)
    
    $statusX = $margin + $lockBtn.Width + 20
    $statusY = $formHeight - 55
    $statusLabel.Location = New-Object System.Drawing.Point($statusX, $statusY)
}

function Shuffle-ButtonPositions {
    if ($global:locked -and $global:positions.Count -eq $global:buttons.Length) {
        $shuffledPositions = $global:positions | Get-Random -Count $global:positions.Count
        
        for ($i = 0; $i -lt $global:buttons.Length; $i++) {
            $btn = $global:buttons[$i]
            $pos = $shuffledPositions[$i]
            $btn.Location = New-Object System.Drawing.Point($pos.X, $pos.Y)
        }
    }
}

for ($i = 0; $i -lt $animals.Length; $i++) {
    $btn = New-Object System.Windows.Forms.Button
    $btn.Text = ""
    $btn.Size = New-Object System.Drawing.Size(120, 120)
    $btn.Tag = $i
    
    try {
        $scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
        $imagePath = Join-Path $scriptPath "Images\$($animals[$i].Name).png"
        if (Test-Path $imagePath) {
            $image = [System.Drawing.Image]::FromFile($imagePath)
            $btn.BackgroundImage = $image
            $btn.BackgroundImageLayout = "Stretch"
        } else {
            $btn.Text = $animals[$i].Name
            $btn.Font = New-Object System.Drawing.Font("Arial", 10)
        }
    } catch {
        $btn.Text = $animals[$i].Name
        $btn.Font = New-Object System.Drawing.Font("Arial", 10)
    }
    
    $btn.Add_Click({
        param($sender)
        if (-not $global:locked) {
            $global:clickSequence += $sender.Tag
            $sender.BackColor = [System.Drawing.Color]::LightBlue
        } else {
            $global:clickSequence += $sender.Tag
            $sender.BackColor = [System.Drawing.Color]::LightGreen
        }
    })
    
    $form.Controls.Add($btn)
    $global:buttons += $btn
}

$lockBtn = New-Object System.Windows.Forms.Button
$lockBtn.Text = "Lock"
$lockBtn.Font = New-Object System.Drawing.Font("Arial", 12, [System.Drawing.FontStyle]::Bold)
$lockBtn.Size = New-Object System.Drawing.Size(100, 30)
$lockBtn.BackColor = [System.Drawing.Color]::Orange

$lockBtn.Add_Click({
    if ($global:clickSequence.Count -gt 0) {
        $global:lockSequence = $global:clickSequence.Clone()
        $global:locked = $true
        $statusLabel.Text = "Status: Locked"
        $statusLabel.ForeColor = [System.Drawing.Color]::Red
        
        $global:clickSequence = @()
        foreach ($btn in $global:buttons) {
            $btn.BackColor = [System.Drawing.Color]::Empty
        }
        
        $lockBtn.Visible = $false
        $unlockBtn.Visible = $true
        
        Start-Lock
    } else {
        [System.Windows.Forms.MessageBox]::Show("Please select at least one ocean animal", "Information", [System.Windows.Forms.MessageBoxButtons]::OK, [System.Windows.Forms.MessageBoxIcon]::Information)
    }
})

$form.Controls.Add($lockBtn)

$unlockBtn = New-Object System.Windows.Forms.Button
$unlockBtn.Text = "Unlock"
$unlockBtn.Font = New-Object System.Drawing.Font("Arial", 12, [System.Drawing.FontStyle]::Bold)
$unlockBtn.Size = New-Object System.Drawing.Size(100, 30)
$unlockBtn.BackColor = [System.Drawing.Color]::LightGreen
$unlockBtn.Visible = $false

$unlockBtn.Add_Click({
    if ($global:locked) {
        if (Compare-Object $global:clickSequence $global:lockSequence -SyncWindow 0) {
            $global:showingMessageBox = $true
            [System.Windows.Forms.MessageBox]::Show("Unlock failed, please try again", "Error", [System.Windows.Forms.MessageBoxButtons]::OK, [System.Windows.Forms.MessageBoxIcon]::Error)
            $global:showingMessageBox = $false
            
            $global:clickSequence = @()
            foreach ($btn in $global:buttons) {
                $btn.BackColor = [System.Drawing.Color]::Empty
            }
        } else {
            $global:locked = $false
            $statusLabel.Text = "Status: Unlocked"
            $statusLabel.ForeColor = [System.Drawing.Color]::Black
            Stop-Lock
            $global:clickSequence = @()
            foreach ($btn in $global:buttons) {
                $btn.BackColor = [System.Drawing.Color]::Empty
            }
            
            $unlockBtn.Visible = $false
            $lockBtn.Visible = $true
            
            [System.Windows.Forms.MessageBox]::Show("Unlock successful", "Information", [System.Windows.Forms.MessageBoxButtons]::OK, [System.Windows.Forms.MessageBoxIcon]::Information)
        }
    }
})

$form.Controls.Add($unlockBtn)

$form.Add_Resize({ Update-ButtonLayout })

function Start-Lock {
    $form.WindowState = "Maximized"
    $form.TopMost = $true
    
    $form.FormBorderStyle = "None"
    $form.ControlBox = $false
    $form.MaximizeBox = $false
    $form.MinimizeBox = $false
    $form.Text = ""
}

function Stop-Lock {
    $form.FormBorderStyle = "Sizable"
    $form.ControlBox = $true
    $form.MaximizeBox = $true
    $form.MinimizeBox = $false
    $form.Text = "Ocean Aquarium Lock Screen"
    
    $form.WindowState = "Normal"
    $form.Size = New-Object System.Drawing.Size(1000, 700)
    $form.StartPosition = "CenterScreen"
}

$form.Add_KeyDown({
    param($sender, $e)
    if ($global:locked -and -not $global:showingMessageBox) {
        if ($e.KeyCode -ne "Tab" -and $e.KeyCode -ne "Enter") {
            $e.Handled = $true
        }
    }
})

$form.Add_MouseDown({
    param($sender, $e)
    if ($global:locked -and -not $global:showingMessageBox) {
        $form.Activate()
    }
})

$timer = New-Object System.Windows.Forms.Timer
$timer.Interval = 50
$timer.Add_Tick({
    if ($global:locked -and -not $global:showingMessageBox) {
        if ($form.WindowState -ne "Maximized") {
            $form.WindowState = "Maximized"
        }
        
        $form.Activate()
    }
})
$timer.Start()

$shuffleTimer = New-Object System.Windows.Forms.Timer
$shuffleTimer.Interval = 8000
$shuffleTimer.Add_Tick({ Shuffle-ButtonPositions })
$shuffleTimer.Start()

$form.Add_FormClosing({
    param($sender, $e)
    if ($global:locked) {
        $e.Cancel = $true
    }
})

Update-ButtonLayout

$form.ShowDialog() | Out-Null

$timer.Stop()
$timer.Dispose()
$shuffleTimer.Stop()
$shuffleTimer.Dispose()
