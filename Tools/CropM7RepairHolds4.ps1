$srcDir = 'C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved'
$shots = @(
    'M7R4_Shotgun_Back','M7R4_Shotgun_Side','M7R4_Shotgun_TQ','M7R4_Shotgun_Aim','M7R4_Shotgun_Walk','M7R4_Shotgun_Fire','M7R4_Shotgun_Reload',
    'M7R4_M1911_Walk','M7R4_M1911_Fire','M7R4_M1911_Reload','M7R4_M1911_Aim',
    'M7R4_Revolver_Walk','M7R4_Revolver_Fire','M7R4_Revolver_Reload','M7R4_Revolver_Aim',
    'M7R4_Rifle_Walk','M7R4_Rifle_Fire','M7R4_Rifle_Reload','M7R4_Rifle_Aim'
)
foreach ($s in $shots) {
    & 'C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\Tools\CropM7Shot.ps1' -Src (Join-Path $srcDir ($s + '.png')) -Dst (Join-Path $srcDir ($s + '_crop.png')) -X 760 -Y 220 -W 420 -H 520
}
