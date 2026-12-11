  // A CU's selected skip is already known here. Read its realised amplitudes
  // at CTU exit, after all TU component callbacks have filled the current grid.
  void finish()
  {
    if (pending.empty()) return;
    CHECK(!active.current, "CTU-final target has no current causal grid");
    for (const auto &item:pending)
    {
      const Sites &r=item.first;
      const auto &record=item.second;
      int32_t next=0;
      for(unsigned y=r.y;y<r.Y;++y)
        for(unsigned x=r.x;x<r.X;++x)
          next+=active.current->level.at(y*active.current->stride+x)!=0;
      CHECK(next<0 || unsigned(next)>r.size(), "invalid actual quantized support");
      CHECK(std::fwrite(record.data(),sizeof(int32_t),record.size(),output)!=record.size() ||
            std::fwrite(&next,sizeof(next),1,output)!=1,"closed CTU target pipe");
    }
    pending.clear();
  }
