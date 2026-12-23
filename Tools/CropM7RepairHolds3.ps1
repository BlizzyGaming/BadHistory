$srcDir = 'C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved'
$shots = @(
    'M7R3_M1911_Side','M7R3_M1911_TQ','M7R3_M1911_Back','M7R3_M1911_Aim','M7R3_M1911_Walk',
    'M7R3_Revolver_Side','M7R3_Revolver_TQ','M7R3_Revolver_Back','M7R3_Revolver_Aim','M7R3_Revolver_Walk',
    'M7R3_Shotgun_Side','M7R3_Shotgun_TQ','M7R3_Shotgun_Back','M7R3_Shotgun_Aim','M7R3_Shotgun_Walk',
    'M7R3_Rifle_Side','M7R3_Rifle_TQ','M7R3_Rifle_Back','M7R3_Rifle_Aim','M7R3_Rifle_Walk'
)
foreach ($s in $shots) {
    & 'C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\Tools\CropM7Shot.ps1' -Src (Join-Path $srcDir ($s + '.png')) -Dst (Join-Path $srcDir ($s + '_crop.png')) -X 760 -Y 220 -W 420 -H 520
}
