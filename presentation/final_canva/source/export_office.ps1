param(
    [Parameter(Mandatory)]
    [ValidateSet('Draft', 'Final')]
    [string] $Round
)

$ErrorActionPreference = 'Stop'
$work = (Resolve-Path 'build/final-canva').Path
$output = (Resolve-Path 'presentation/final_canva').Path
$deckName = 'Presentazione_Cibernetica_Fisiologica'
$scriptName = 'Copione_Cibernetica_Fisiologica'
$questionsName = 'Domande_e_Risposte_Esame'
$roundFolder = Join-Path $work $Round
$renderFolder = Join-Path $roundFolder 'slides'
New-Item -ItemType Directory -Force $renderFolder | Out-Null
$destination = if ($Round -eq 'Final') { $output } else { $roundFolder }
$officeLocal = Join-Path ([System.IO.Path]::GetTempPath()) ("Cibernetica-Office-" + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory $officeLocal | Out-Null
$localDraft = Join-Path $officeLocal 'draft.pptx'
$localDeck = Join-Path $officeLocal "$deckName.pptx"
Copy-Item -LiteralPath (Join-Path $work 'draft.pptx') -Destination $localDraft

$powerPoint = New-Object -ComObject PowerPoint.Application
$presentation = $powerPoint.Presentations.Open($localDraft, 0, 0, 0)
$bounds = [System.Collections.Generic.List[object]]::new()
$animations = [ordered]@{}
try {
    $animatedSlides = @(2, 5, 11, 12, 16)
    foreach ($slide in $presentation.Slides) {
        $number = $slide.SlideIndex
        if ($number -in $animatedSlides) {
            $stages = $slide.Shapes | Where-Object { $_.Name -match '^stage-[2-9]-' } |
                Group-Object -Property { [int]($_.Name -split '-')[1] } | Sort-Object Name
            $sequence = $slide.TimeLine.MainSequence
            foreach ($stage in $stages) {
                $trigger = 1
                foreach ($shape in $stage.Group) {
                    $null = $sequence.AddEffect($shape, 1, 0, $trigger, -1)
                    $trigger = 2
                }
            }
            $animations["$number"] = $sequence.Count
        }

        foreach ($shape in $slide.Shapes) {
            if ($shape.HasTextFrame -eq -1 -and $shape.TextFrame.HasText -eq -1) {
                $range = $shape.TextFrame2.TextRange
                $bounds.Add([pscustomobject]@{
                    slide = $number
                    name = $shape.Name
                    text = $shape.TextFrame.TextRange.Text
                    shapeWidth = [double]$shape.Width
                    shapeHeight = [double]$shape.Height
                    textWidth = [double]$range.BoundWidth
                    textHeight = [double]$range.BoundHeight
                })
            }
        }
        $image = Join-Path $renderFolder ('slide-{0:00}.png' -f $number)
        $slide.Export($image, 'PNG', 1920, 1080)
    }
    $presentation.SaveCopyAs($localDeck, 24, 0)
    Copy-Item -LiteralPath $localDeck -Destination (Join-Path $destination "$deckName.pptx") -Force
    $presentation.SaveAs((Join-Path $destination "$deckName.pdf"), 32)
    $info = [ordered]@{
        PowerPoint = $powerPoint.Version
        slides = $presentation.Slides.Count
        widthPoints = $presentation.PageSetup.SlideWidth
        heightPoints = $presentation.PageSetup.SlideHeight
        animations = $animations
    }
} finally {
    $presentation.Saved = -1
    $presentation.Close()
}

$word = New-Object -ComObject Word.Application
try {
    $word.DisplayAlerts = 0
    $info.Word = $word.Version
    foreach ($name in @($scriptName, $questionsName)) {
        $folder = if ($name -eq $scriptName) { $output } else { $work }
        $document = $word.Documents.Open((Join-Path $folder "$name.docx"), $false, $true)
        try {
            $document.ExportAsFixedFormat((Join-Path $destination "$name.pdf"), 17)
        } finally {
            $document.Close($false)
        }
    }
} finally {
    if ($word.Documents.Count -eq 0) { $word.Quit() }
}
$info | ConvertTo-Json -Depth 4 | Set-Content (Join-Path $roundFolder 'office.json') -Encoding UTF8
$bounds | ConvertTo-Json -Depth 4 | Set-Content (Join-Path $roundFolder 'bounds.json') -Encoding UTF8
Remove-Item -LiteralPath $localDraft,$localDeck -ErrorAction SilentlyContinue
Remove-Item -LiteralPath $officeLocal -ErrorAction SilentlyContinue
