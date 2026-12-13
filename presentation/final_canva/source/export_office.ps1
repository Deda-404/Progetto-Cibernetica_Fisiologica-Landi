param(
    [Parameter(Mandatory)]
    [ValidateSet('Draft', 'Final')]
    [string] $Round,
    [switch] $DeckOnly,
    [switch] $Short
)

$ErrorActionPreference = 'Stop'
$work = (Resolve-Path 'build/exam').Path
$output = (Resolve-Path 'presentation/final_canva').Path
$deckName = 'Presentazione_Cibernetica_Fisiologica'
$scriptName = 'Copione_Cibernetica_Fisiologica'
$questionsName = 'Domande_e_Risposte_Esame'
$inputFile = 'draft.pptx'
if ($Short) {
    $deckName += '_Sintesi'
    $inputFile = 'short.pptx'
    $DeckOnly = $true
}
$roundFolder = Join-Path $work ($Round + $(if ($Short) {'Short'} else {''}))
$renderFolder = Join-Path $roundFolder 'slides'
New-Item -ItemType Directory -Force $renderFolder | Out-Null
$destination = if ($Round -eq 'Final') { $output } else { $roundFolder }
$officeLocal = Join-Path ([System.IO.Path]::GetTempPath()) ("Cibernetica-Office-" + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory $officeLocal | Out-Null
$localDraft = Join-Path $officeLocal 'draft.pptx'
$localDeck = Join-Path $officeLocal "$deckName.pptx"
$localDeckPdf = Join-Path $officeLocal "$deckName.pdf"
Copy-Item -LiteralPath (Join-Path $work $inputFile) -Destination $localDraft

$powerPoint = New-Object -ComObject PowerPoint.Application
$presentation = $powerPoint.Presentations.Open($localDraft, 0, 0, 0)
$animatedSlides = 1..$presentation.Slides.Count
try {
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
        }
    }
    $presentation.SaveCopyAs($localDeck, 24, 0)
} finally {
    $presentation.Saved = -1
    $presentation.Close()
}

$presentation = $powerPoint.Presentations.Open($localDeck, -1, 0, 0)
$bounds = [System.Collections.Generic.List[object]]::new()
$animations = [ordered]@{}
try {
    foreach ($slide in $presentation.Slides) {
        $number = $slide.SlideIndex
        if ($number -in $animatedSlides) {
            $animations["$number"] = $slide.TimeLine.MainSequence.Count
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
        $slide.Export($image, 'PNG', 3840, 2160)
    }
    $presentation.SaveAs($localDeckPdf, 32)
    Copy-Item -LiteralPath $localDeck -Destination (Join-Path $destination "$deckName.pptx") -Force
    Copy-Item -LiteralPath $localDeckPdf -Destination (Join-Path $destination "$deckName.pdf") -Force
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

if (-not $DeckOnly) {
    $word = New-Object -ComObject Word.Application
    try {
        $word.DisplayAlerts = 0
        $info.Word = $word.Version
        foreach ($name in @($scriptName, $questionsName)) {
            $folder = $output
            $localDoc = Join-Path $officeLocal "$name.docx"
            $localPdf = Join-Path $officeLocal "$name.pdf"
            Copy-Item -LiteralPath (Join-Path $folder "$name.docx") -Destination $localDoc
            $document = $word.Documents.Open($localDoc, $false, $true)
            try {
                $document.ExportAsFixedFormat($localPdf, 17)
            } finally {
                $document.Close($false)
            }
            Copy-Item -LiteralPath $localPdf -Destination (Join-Path $destination "$name.pdf") -Force
            Remove-Item -LiteralPath $localDoc,$localPdf -ErrorAction SilentlyContinue
        }
    } finally {
        if ($word.Documents.Count -eq 0) { $word.Quit() }
    }
}
$info | ConvertTo-Json -Depth 4 | Set-Content (Join-Path $roundFolder 'office.json') -Encoding UTF8
$bounds | ConvertTo-Json -Depth 4 | Set-Content (Join-Path $roundFolder 'bounds.json') -Encoding UTF8
Remove-Item -LiteralPath $localDraft,$localDeck,$localDeckPdf -ErrorAction SilentlyContinue
Remove-Item -LiteralPath $officeLocal -ErrorAction SilentlyContinue
