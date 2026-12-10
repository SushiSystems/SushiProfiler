/**************************************************************************/
/* SushiProfilerTesting.hpp                                               */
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
 * @file SushiProfilerTesting.hpp
 * @brief Includes the headers that stand in for a real part of SushiProfiler in a consumer's test: the manual tick source and poll clock, and the in-memory contributor, record writer, source and stream writer.
 * @author Mustafa Garip
 * @see modules/tools/umbrella/README.md
 */

#pragma once

#include <SushiProfiler/clock/manual_tick_source.hpp>
#include <SushiProfiler/consumer/manual_poll_clock.hpp>
#include <SushiProfiler/environment/memory_contributor.hpp>
#include <SushiProfiler/record_writers/memory_record_writer.hpp>
#include <SushiProfiler/sources/memory_source.hpp>
#include <SushiProfiler/stream_writers/memory_stream_writer.hpp>
