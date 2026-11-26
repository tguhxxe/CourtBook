<?php

use SebastianBergmann\CodeCoverage\Node\File;

require dirname(__DIR__).'/vendor/autoload.php';

$root = dirname(__DIR__);
$coverage = require $root.'/docs/evidence/lab-session/coverage.cov';
$report = $coverage->getReport();
$result = ['scope' => 'Four source files; method metrics for cancellation listed separately', 'files' => [], 'methods' => []];
foreach ($report as $node) {
    if (! $node instanceof File) {
        continue;
    }
    $result['files'][$node->name()] = [
        'lines' => [$node->numberOfExecutedLines(), $node->numberOfExecutableLines()],
        'branches' => [$node->numberOfExecutedBranches(), $node->numberOfExecutableBranches()],
        'paths' => [$node->numberOfExecutedPaths(), $node->numberOfExecutablePaths()],
    ];
    foreach ($node->classes() as $class) {
        foreach ($class['methods'] as $name => $method) {
            $result['methods'][$class['className'].'::'.$name] = array_intersect_key($method, array_flip([
                'startLine', 'endLine', 'executableLines', 'executedLines', 'executableBranches', 'executedBranches', 'executablePaths', 'executedPaths', 'ccn',
            ]));
        }
    }
}
$json = json_encode($result, JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES);
file_put_contents($root.'/docs/evidence/lab-session/coverage-summary.json', $json.PHP_EOL);
echo $json.PHP_EOL;
