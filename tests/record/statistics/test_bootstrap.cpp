/**************************************************************************/
/* test_bootstrap.cpp                                                     */
/**************************************************************************/
/*                          This file is part of:                         */
/*                              SushiProfiler                             */
/*              https://github.com/SushiSystems/SushiProfiler             */
/*                         https://sushisystems.io                        */
/**************************************************************************/
/* Copyright (c) 2026-present Mustafa Garip & Sushi Systems               */
/*                                                                        */
/* Licensed under the Apache License, Version 2.0 (the "License"); you    */
/* may not use this file except in compliance with the License. You may   */
/* obtain a copy of the License at                                        */
/*                                                                        */
/*     https://www.apache.org/licenses/LICENSE-2.0                        */
/*                                                                        */
/* Unless required by applicable law or agreed to in writing, software    */
/* distributed under the License is distributed on an "AS IS" BASIS,      */
/* WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or        */
/* implied. See the License for the specific language governing           */
/* permissions and limitations under the License.                         */
/**************************************************************************/

/**
 * @file test_bootstrap.cpp
 * @brief Tests that the bootstrap interval repeats and matches an independent computation.
 * @author Mustafa Garip
 * @see tests/record/statistics/README.md
 */

#include <SushiProfiler/statistics/bootstrap.hpp>

#include <gtest/gtest.h>

using SushiProfiler::bootstrap_median_interval;
using SushiProfiler::BootstrapSettings;
using SushiProfiler::Interval;

namespace
{
    /// @brief Ten step times with one outlier.
    const std::vector<double> K_STEPS = {10.0, 12.0, 11.0, 13.0, 50.0,
                                         12.0, 11.0, 14.0, 12.0, 13.0};
} // namespace

TEST(Small_Bootstrap, TheSameSeedGivesTheSameInterval)
{
    const Interval first = bootstrap_median_interval(K_STEPS);
    const Interval second = bootstrap_median_interval(K_STEPS);

    EXPECT_EQ(first.low, second.low);
    EXPECT_EQ(first.high, second.high);
}

TEST(Small_CharacterizationBootstrap, TheDefaultSeedGivesThePinnedInterval)
{
    // The pinned ends come from a Python reimplementation that is not in the repository.
    const Interval interval = bootstrap_median_interval(K_STEPS);

    EXPECT_EQ(interval.low, 11.0);
    EXPECT_EQ(interval.high, 13.5);
}

TEST(Small_Bootstrap, TheIntervalHoldsTheMedianAndIgnoresTheOutlier)
{
    BootstrapSettings settings;
    settings.seed = 42U;
    const Interval interval = bootstrap_median_interval(K_STEPS, settings);

    EXPECT_LE(interval.low, 12.0);
    EXPECT_GE(interval.high, 12.0);
    EXPECT_LT(interval.high, 50.0);
}

TEST(Small_Bootstrap, OneSampleGivesAPointInterval)
{
    const Interval interval = bootstrap_median_interval({4.0});

    EXPECT_EQ(interval.low, 4.0);
    EXPECT_EQ(interval.high, 4.0);
}
